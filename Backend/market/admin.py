from django.contrib import admin
from django.contrib.auth.models import Group, User
from allauth.account.models import EmailAddress
from allauth.socialaccount.models import SocialAccount, SocialApp, SocialToken
from allauth.mfa.models import Authenticator
from Database.models import Member, Tier, Ticket

for model in (User, Group, EmailAddress, SocialAccount, SocialApp, SocialToken, Authenticator):
    if admin.site.is_registered(model):
        admin.site.unregister(model)

@admin.register(Member)
class MemberAdmin(admin.ModelAdmin):
    list_display = ("user", "display_name", "registration", "status", "worker")
    list_filter = ("status", "worker")
    search_fields = ("user__email", "display_name", "registration")
    readonly_fields = ("user", "display_name", "registration")
    fields = ("user", "display_name", "registration", "status", "worker")

    def has_add_permission(self, request):
        return False

admin.site.register(Tier)
admin.site.register(Ticket)
admin.site.site_header = "Black Market administration"
