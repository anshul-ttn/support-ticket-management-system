from django.contrib import admin

from ticket.models import Comment, Ticket, User


@admin.register(User)
class UserAdmin(admin.ModelAdmin):
    list_display = ("name", "email", "role")
    list_filter = ("role",)
    search_fields = ("name", "email")


@admin.register(Ticket)
class TicketAdmin(admin.ModelAdmin):
    list_display = ("title", "status", "priority", "assigned_to", "created_by", "created_at")
    list_filter = ("status", "priority")
    search_fields = ("title", "description")


@admin.register(Comment)
class CommentAdmin(admin.ModelAdmin):
    list_display = ("ticket", "created_by", "created_at")
    search_fields = ("message", "id")
