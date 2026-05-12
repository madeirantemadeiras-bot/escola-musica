from django.db import models


class Polo(models.Model):

    nome = models.CharField(
        max_length=100
    )

    endereco = models.CharField(
        max_length=200,
        blank=True,
        null=True
    )

    telefone = models.CharField(
        max_length=20,
        blank=True,
        null=True
    )

    def __str__(self):
        return self.nome


class Aluno(models.Model):

    STATUS_PAGAMENTO = [
        ('pago', 'Pago'),
        ('aberto', 'Em aberto'),
        ('atrasado', 'Atrasado'),
    ]

    polo = models.ForeignKey(
        Polo,
        on_delete=models.CASCADE,
        related_name='alunos',
        null=True,
        blank=True
    )

    nome = models.CharField(max_length=100)

    endereco = models.CharField(
        max_length=200
    )

    email = models.EmailField()

    telefone = models.CharField(
        max_length=20
    )

    instrumento = models.CharField(
        max_length=50
    )

    dia_aula = models.CharField(
        max_length=20
    )

    horario_aula = models.CharField(
        max_length=20
    )

    professor = models.CharField(
        max_length=100
    )

    valor_mensalidade = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        default=0
    )

    data_vencimento = models.PositiveIntegerField(
        default=10,
        verbose_name='Dia do vencimento'
    )

    status_pagamento = models.CharField(
        max_length=10,
        choices=STATUS_PAGAMENTO,
        default='aberto'
    )

    def save(self, *args, **kwargs):

        from finance.models import MovimentacaoCaixa

        antigo_status = None

        if self.pk:

            antigo_status = (
                Aluno.objects
                .get(pk=self.pk)
                .status_pagamento
            )

        super().save(*args, **kwargs)

        if (
            self.status_pagamento == 'pago'
            and antigo_status != 'pago'
        ):

            ja_existe = (
                MovimentacaoCaixa.objects.filter(
                    descricao=f"Mensalidade {self.nome}",
                    valor=self.valor_mensalidade,
                    tipo='entrada'
                ).exists()
            )

            if not ja_existe:

                MovimentacaoCaixa.objects.create(
                    descricao=f"Mensalidade {self.nome}",
                    valor=self.valor_mensalidade,
                    tipo='entrada'
                )

    def __str__(self):
        return self.nome