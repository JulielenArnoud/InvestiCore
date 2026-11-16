from dataclasses import dataclass
from datetime import date
from decimal import Decimal, InvalidOperation


@dataclass(frozen=True)
class ExpenseReceipt:
    """Dados do comprovante anexado à despesa."""
    storage_key: str
    filename: str
    content_type: str
    size_bytes: int
    checksum: str


# EXPERIMENTO PADRÕES DE PROJETO:
# Usamos @dataclass para que o Python crie o __init__ automaticamente com base
# nos atributos abaixo. Assim evitamos escrever "self.campo = campo" repetidamente.
class Expense:
    """
    Entidade de Domínio representando uma Despesa vinculada a um Caso.
    """

    def __init__(
        self,
        expense_id: int | None = None,
        description: str = "",
        amount: Decimal = Decimal("0.00"),
        date: date | None = None,
        expense_type: str | None = None,
        type: str | None = None,
        case_id: int | None = None,
        invoice_id: int | None = None,
        receipt: ExpenseReceipt | None = None,
    ):
        # Construtor flexível que aceita tanto positional quanto keyword arguments
        # e mantém total compatibilidade com o banco de dados e testes legados.
        resolved_type = expense_type or type or "OUTROS"
        self.expense_id = expense_id
        self.description = description
        self.amount = Decimal(str(amount)) if amount is not None else Decimal("0.00")
        self.date = date
        self.case_id = case_id
        self.invoice_id = invoice_id
        self.receipt = receipt
        self.expense_type = resolved_type
        self.is_consolidated: bool = False

    # Propriedades para conveniência: facilitam o acesso sem se preocupar com o nome exato
    @property
    def id(self) -> int | None:
        """Alias para facilitar o uso na API (que espera 'id' em vez de 'expense_id')."""
        return self.expense_id

    @property
    def type(self) -> str:
        """Alias legado para compatibilidade com partes antigas do sistema."""
        return self.expense_type

    @property
    def receipt_filename(self) -> str | None:
        """Retorna o nome do comprovante de forma direta se existir."""
        return self.receipt.filename if self.receipt else None

    # =========================================================================
    # PADRÃO FACTORY METHOD (Método de Fábrica)
    # =========================================================================
    # Em vez de espalhar validações de campos (ex: centavos, valor positivo, texto
    # não vazio) pelos use cases ou controllers, encapsulamos aqui!
    # Qualquer parte do sistema que queira criar uma NOVA despesa chamará Expense.create()
    # garantindo que ela nunca nasça com dados inválidos.
    @classmethod
    def create(
        cls,
        case_id: int,
        description: str,
        amount: Decimal | str | float,
        expense_date: date,
        expense_type: str,
        receipt: ExpenseReceipt | None = None,
    ) -> "Expense":
        """
        Fábrica de criação de uma nova despesa com validação das regras de negócio.
        """
        # 1. Validação de texto não vazio
        clean_description = (description or "").strip()
        if not clean_description:
            raise ValueError("A descrição da despesa é obrigatória.")

        # 2. Validação e conversão monetária
        try:
            parsed_amount = Decimal(str(amount))
        except (ArithmeticError, ValueError, InvalidOperation):
            raise ValueError("O valor da despesa é inválido.") from None

        if not parsed_amount.is_finite() or parsed_amount <= 0:
            raise ValueError("O valor da despesa deve ser maior que zero.")

        # Máximo de duas casas decimais (centavos)
        if parsed_amount != parsed_amount.quantize(Decimal("0.01")):
            raise ValueError("O valor deve ter no máximo duas casas decimais.")

        # Limite máximo permitido pelo sistema
        if parsed_amount >= Decimal("10000000000"):
            raise ValueError("O valor excede o limite permitido.")

        # 3. Validação do tipo de despesa
        clean_type = (expense_type or "").strip()
        if not clean_type:
            raise ValueError("O tipo da despesa é obrigatório.")

        # 4. Retorna uma instância 100% válida e consistente
        return cls(
            expense_id=None,
            case_id=case_id,
            description=clean_description,
            amount=parsed_amount,
            date=expense_date,
            expense_type=clean_type,
            receipt=receipt,
        )

    def consolidar(self) -> None:
        """Marca a despesa como consolidada na fatura."""
        self.is_consolidated = True
