
from django.contrib import admin
from django.utils.html import format_html   # за showAdmin

from .models import (
    Hall, Seat, Tag, Show,
    Ticket, ResaleListing, Voucher,
    Comment, Notification, Session,
)


@admin.register(Show)
#class ShowAdmin(admin.ModelAdmin):
    #list_display = ('title', 'show_date', 'show_time', 'hall')
    #list_filter  = ('show_date', 'hall', 'tags')
    #filter_horizontal = ('tags',)     # <-- така ще има двуколонен widget

class ShowAdmin(admin.ModelAdmin):
    list_display = ('title', 'hall', 'created_at')
    # за да виждаш полето poster:
    readonly_fields = ('preview_poster',)
    filter_horizontal = ('tags',) 
    fieldsets = (
        (None, {
            'fields': ('title', 'description', 'hall', 'tags', 'poster')
        }),
    )

    def preview_poster(self, obj):
        if obj.poster:
            return format_html('<img src="{}" style="max-height:200px;" />', obj.poster.url)
        return "-"
    preview_poster.short_description = "Preview"


admin.site.register(Hall)
admin.site.register(Seat)
admin.site.register(Tag)
admin.site.register(Session)
admin.site.register(Ticket)
admin.site.register(ResaleListing)
admin.site.register(Voucher)
admin.site.register(Comment)
admin.site.register(Notification)
