from django.shortcuts import render
from django.contrib.admin.views.decorators import staff_member_required
from .models import MovimentacaoCaixa

from alunos.models import Aluno

from django.db.models import Sum

from decimal import Decimal

from datetime import datetime


@staff_member_required
def dashboard_admin_view(request):

    # FINANCEIRO
    entradas = (
        MovimentacaoCaixa.objects
        .filter(tipo='entrada')
        .aggregate(total=Sum('valor'))['total']
        or Decimal('0.00')
    )

    saidas = (
        MovimentacaoCaixa.objects
        .filter(tipo='saida')
        .aggregate(total=Sum('valor'))['total']
        or Decimal('0.00')
    )

    lucro = entradas - saidas

    caixa_escola = lucro * Decimal('0.30')

    # DATA ATUAL
    hoje = datetime.now().day

    # ALUNOS COM VENCIMENTO HOJE
    alunos_vencendo = Aluno.objects.filter(
        data_vencimento=hoje
    )

    mensagens_cobranca = []

    for aluno in alunos_vencendo:

        mensagem = (
            f"{aluno.nome}, sua mensalidade vence hoje "
            f"({aluno.data_vencimento}).\n\n"
            f"Mantenha o pagamento em dia e evite "
            f"eventuais cobranças.\n\n"
            f"Contamos com sua colaboração.\n\n"
            f"Atenciosamente:\n"
            f"Escola de Música Dois & Um"
        )

        mensagens_cobranca.append({
            'aluno': aluno.nome,
            'telefone': aluno.telefone,
            'mensagem': mensagem
        })

    context = {
        'entradas': entradas,
        'saidas': saidas,
        'lucro': lucro,
        'caixa_escola': caixa_escola,
        'mensagens_cobranca': mensagens_cobranca,
    }

    return render(
        request,
        'admin/dashboard.html',
        context
    )