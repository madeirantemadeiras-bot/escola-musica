from django.contrib import admin
from django.urls import reverse
from django.utils.html import format_html

from .models import Aluno, Polo


@admin.register(Polo)
class PoloAdmin(admin.ModelAdmin):

    list_display = (
        'nome',
        'telefone',
        'ver_alunos',
    )

    def ver_alunos(self, obj):

        url = (
            reverse('admin:alunos_aluno_changelist')
            + f'?polo__id__exact={obj.id}'
        )

        return format_html(
            '<a class="button" href="{}">Ver alunos</a>',
            url
        )

    ver_alunos.short_description = 'Alunos'


@admin.register(Aluno)
class AlunoAdmin(admin.ModelAdmin):

    list_display = (
        'nome',
        'polo',
        'instrumento',
        'professor',
        'status_pagamento'
    )

    list_filter = (
        'polo',
        'instrumento',
        'status_pagamento'
    )

    search_fields = (
        'nome',
        'telefone',
        'professor'
    )

    def has_module_permission(self, request):

        return False