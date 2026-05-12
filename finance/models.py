from django.db import models
from django.db.models import Sum
from decimal import Decimal
from alunos.models import Aluno
from datetime import date


class Mensalidade(models.Model):
    STATUS = [
        ('pago', 'Pago'),
        ('aberto', 'Em aberto'),
        ('atrasado', 'Atrasado'),
    ]

    aluno = models.ForeignKey(
        Aluno,
        on_delete=models.CASCADE,
        related_name='mensalidades'
    )

    valor = models.DecimalField(max_digits=10, decimal_places=2)
    vencimento = models.DateField()
    status = models.CharField(max_length=10, choices=STATUS, default='aberto')
    data_pagamento = models.DateField(null=True, blank=True)

    def __str__(self):
        return f"{self.aluno.nome} - {self.status}"


class MovimentacaoCaixa(models.Model):
    TIPOS = [
        ('entrada', 'Entrada'),
        ('saida', 'Saída'),
    ]

    descricao = models.CharField(max_length=200)
    valor = models.DecimalField(max_digits=10, decimal_places=2)
    tipo = models.CharField(max_length=10, choices=TIPOS)
    data = models.DateField(auto_now_add=True)

    def __str__(self):
        return f"{self.tipo} - {self.valor}"


class DespesaFixa(models.Model):

    nome = models.CharField(max_length=100)

    valor = models.DecimalField(
        max_digits=10,
        decimal_places=2
    )

    dia_vencimento = models.IntegerField()

    ativa = models.BooleanField(default=True)

    ultima_geracao = models.DateField(
        null=True,
        blank=True
    )

    def save(self, *args, **kwargs):

        super().save(*args, **kwargs)

        hoje = date.today()

        ja_lancou_esse_mes = (
            self.ultima_geracao and
            self.ultima_geracao.month == hoje.month and
            self.ultima_geracao.year == hoje.year
        )

        if self.ativa and hoje.day >= self.dia_vencimento and not ja_lancou_esse_mes:

            MovimentacaoCaixa.objects.create(
                descricao=f"Despesa Fixa - {self.nome}",
                valor=self.valor,
                tipo='saida'
            )

            self.ultima_geracao = hoje

            super().save(update_fields=['ultima_geracao'])

    def __str__(self):
        return self.nome


class Socio(models.Model):
    nome = models.CharField(max_length=100)
    porcentagem = models.DecimalField(max_digits=5, decimal_places=2)

    def porcentagem_formatada(self):
        return f"{self.porcentagem}%"

    porcentagem_formatada.short_description = "Porcentagem"

    def lucro_atual(self):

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

        lucro_liquido = entradas - saidas

        return lucro_liquido * (
            self.porcentagem / Decimal('100.0')
        )

    def __str__(self):
        return self.nome


def caixa_escola():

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

    lucro_liquido = entradas - saidas

    return lucro_liquido * Decimal('0.30')