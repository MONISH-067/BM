from ipaddress import ip_address
from django import forms
from django.conf import settings
from django.contrib import messages
from django.contrib.auth import get_user_model, logout
from django.contrib.auth.decorators import login_required
from django.db.models import F
from django.http import Http404
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST
from allauth.account.models import Login
from allauth.account.internal.flows.login import perform_login
from Database.models import Member, Ticket, Tier


def home(request):
    return render(request, "home.html", {"tiers": Tier.objects.all()})


def pricing(request, position):
    tier = get_object_or_404(Tier, position=position)
    return render(request, "tier.html", {"tier": tier})


def signin(request):
    if request.user.is_authenticated:
        return redirect("account")
    return render(request, "signin.html", {"preview": settings.LOCAL_PREVIEW})


@require_POST
def preview(request):
    if not settings.LOCAL_PREVIEW or not ip_address(request.META["REMOTE_ADDR"]).is_loopback:
        raise Http404
    user, created = get_user_model().objects.get_or_create(username="local-preview",
                  defaults={"email": "preview@example.invalid", "first_name": "Preview"})
    if created:
        user.set_unusable_password()
        user.save(update_fields=["password"])
    if not user.is_active or user.is_staff or user.is_superuser:
        raise Http404
    return perform_login(request, Login(user=user, email=user.email, redirect_url="/account/"))


class ProfileForm(forms.ModelForm):
    display_name = forms.CharField(label="Name", max_length=100)
    registration = forms.CharField(label="Registration number", max_length=40)
    class Meta:
        model = Member
        fields = ("display_name", "registration")


@login_required
def account(request):
    member = request.user.member
    form = ProfileForm(request.POST if request.method == "POST" else None, instance=member)
    if request.method == "POST" and form.is_valid():
        if form.has_changed():
            member.status = "pending"
        form.save()
        messages.success(request, "Your profile was saved.")
        return redirect("account")
    return render(request, "account.html", {"member": member, "form": form})


@require_POST
@login_required
def signout(request):
    if request.POST.get("all") == "1":
        Member.objects.filter(user=request.user).update(session_version=F("session_version") + 1)
    logout(request)
    response = redirect("home")
    response.delete_cookie("bm_device")
    return response


class TicketForm(forms.ModelForm):
    class Meta:
        model = Ticket
        fields = ("subject", "message")
        widgets = {"message": forms.Textarea(attrs={"rows": 4})}


def support(request):
    form = TicketForm(request.POST if request.method == "POST" else None)
    tickets = []
    if request.user.is_authenticated:
        tickets = Ticket.objects.filter(member=request.user.member).order_by("-created")
    if request.method == "POST":
        if not request.user.is_authenticated:
            return redirect("account_login")
        if form.is_valid():
            ticket = form.save(commit=False)
            ticket.member = request.user.member
            ticket.save()
            messages.success(request, "Your support ticket was submitted.")
            return redirect("support")
    return render(request, "support.html", {"form": form, "tickets": tickets})


POLICIES = {
    "privacy": ("Privacy policy", "B M S stores your verified email, profile name, registration number, account review status and any support tickets you submit. These details support sign-in, account review and replies to your requests. Contact support to request access, corrections or deletion."),
    "terms": ("Terms of service", "Use your own Google account and provide accurate profile details. You are responsible for following your institution’s rules when using Practice Programs. New accounts require review before access to paid services."),
    "cookies": ("Cookie settings", "Black Market uses essential cookies for your session, form security and the optional remembered device. Sign out of all devices to invalidate remembered devices. You can remove stored cookies in your browser settings."),
    "refunds": ("Refund policy", "The planned order policy allows cancellation for a full wallet refund until work starts. Later cancellations and bank refunds require admin review. Payments are currently closed. Contact support with refund questions."),
}


def policy(request, slug):
    if slug not in POLICIES:
        raise Http404
    title, body = POLICIES[slug]
    return render(request, "policy.html", {"title": title, "body": body})
