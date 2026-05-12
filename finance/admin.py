from django.contrib import admin
from django.urls import path
from django.utils.html import format_html
from django.shortcuts import render

from .models import (
    Mensalidade,
    MovimentacaoCaixa,
    Socio,
    DespesaFixa
)

from decimal import Decimal
from datetime import date, timedelta
from django.db.models import Sum


# -------------------------
# MENSALIDADES
# -------------------------

@admin.register(Mensalidade)
class MensalidadeAdmin(admin.ModelAdmin):

    list_display = (
        'aluno',
        'valor',
        'vencimento',
        'status'
    )

    list_filter = (
        'status',
        'vencimento'
    )

    search_fields = (
        'aluno__nome',
    )


# -------------------------
# CAIXA
# -------------------------

@admin.register(MovimentacaoCaixa)
class MovimentacaoCaixaAdmin(admin.ModelAdmin):

    list_display = (
        'descricao',
        'valor',
        'tipo',
        'data'
    )

    list_filter = (
        'tipo',
    )


# -------------------------
# DESPESAS FIXAS
# -------------------------

@admin.register(DespesaFixa)
class DespesaFixaAdmin(admin.ModelAdmin):

    list_display = (
        'nome',
        'valor',
        'dia_vencimento',
        'ativa'
    )


# -------------------------
# SÓCIOS
# -------------------------

@admin.register(Socio)
class SocioAdmin(admin.ModelAdmin):

    list_display = (
        'nome',
        'porcentagem_formatada',
        'lucro_atual_display'
    )

    def lucro_atual_display(self, obj):

        entradas = MovimentacaoCaixa.objects.filter(
            tipo='entrada'
        ).aggregate(
            total=Sum('valor')
        )['total'] or Decimal('0.00')

        saidas = MovimentacaoCaixa.objects.filter(
            tipo='saida'
        ).aggregate(
            total=Sum('valor')
        )['total'] or Decimal('0.00')

        lucro = entradas - saidas

        valor_socio = (
            lucro * obj.porcentagem / Decimal('100.0')
        )

        caixa_escola = lucro * Decimal('0.30')

        return format_html(
            "Sócio: R$ {} <br>Caixa Escola (30%): R$ {}",
            round(valor_socio, 2),
            round(caixa_escola, 2)
        )

    lucro_atual_display.short_description = "Resumo Financeiro"


# -------------------------
# DASHBOARD
# -------------------------

def dashboard_view(request):

    hoje = date.today()

    primeiro_dia_mes = hoje.replace(day=1)

    entradas_mes = MovimentacaoCaixa.objects.filter(
        tipo='entrada',
        data__gte=primeiro_dia_mes
    )

    saidas_mes = MovimentacaoCaixa.objects.filter(
        tipo='saida',
        data__gte=primeiro_dia_mes
    )

    total_entradas_mes = entradas_mes.aggregate(
        Sum('valor')
    )['valor__sum'] or Decimal('0.00')

    total_saidas_mes = saidas_mes.aggregate(
        Sum('valor')
    )['valor__sum'] or Decimal('0.00')

    lucro_mes = total_entradas_mes - total_saidas_mes

    caixa_escola_mes = lucro_mes * Decimal('0.30')

    context = {
        'total_entradas_mes': total_entradas_mes,
        'total_saidas_mes': total_saidas_mes,
        'lucro_mes': lucro_mes,
        'caixa_escola_mes': caixa_escola_mes,
    }

    return render(
        request,
        'admin/dashboard.html',
        context
    )