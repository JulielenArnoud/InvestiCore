import unittest
from datetime import date

from app.domain.user import User
from app.domain.task import Task
from app.domain.invoice import Invoice
from app.domain.investigated_entity import InvestigatedEntity
from app.domain.field_activity import FieldActivity
from app.domain.expense import Expense
from app.domain.evidence import Evidence
from app.domain.dossier import Dossier
from app.domain.case import Case

from app.domain.profiles.investigator import Investigator
from app.domain.profiles.head_of_investigation import HeadOfInvestigation
from app.domain.profiles.forensic_expert import ForensicExpert
from app.domain.profiles.client import Client
from app.domain.profiles.back_office_analyst import BackOfficeAnalyst

class TestClassCreation(unittest.TestCase):

    def test_create_investigated_entity(self):
        entity = InvestigatedEntity(
            entity_id=1,
            name="Empresa XYZ Ltda",
            type="Pessoa Jurídica",
            document="12.345.678/0001-90",
            address="Av. Paulista, 1000"
        )
        self.assertEqual(entity.name, "Empresa XYZ Ltda")
        self.assertEqual(entity.type, "Pessoa Jurídica")
        self.assertEqual(entity.entity_id, 1)

    def test_create_user(self):
        user = User(
            user_id=101,
            name="Agente Smith",
            email="smith@investigacao.com",
            password="senha_segura123",
            phone=11999998888,
            access_level="Administrador"
        )
        self.assertEqual(user.name, "Agente Smith")
        self.assertEqual(user.access_level, "Administrador")

    def test_create_case(self):
        case = Case(
            case_id=500,
            title="Fraude Corporativa",
            description="Investigação de desvio de fundos",
            status="Em Andamento",
            opening_date=date(2023, 10, 1),
            closing_date=date(2023, 12, 31),
            priority="Alta",
            secrecy_level="Confidencial"
        )
        self.assertEqual(case.title, "Fraude Corporativa")
        self.assertEqual(case.status, "Em Andamento")
        self.assertEqual(case.opening_date, date(2023, 10, 1))

    def test_create_dossier(self):
        dossier = Dossier(
            dossier_id=10,
            registration_number=12345.67,
            creation_date=date(2023, 10, 5),
            observations="Dossiê inicial do caso 500"
        )
        self.assertEqual(dossier.registration_number, 12345.67)
        self.assertEqual(dossier.dossier_id, 10)

    def test_create_task(self):
        task = Task(
            task_id=99,
            description="Coletar depoimento de testemunha",
            status="Pendente",
            deadline=date(2023, 10, 15),
            priority="Média"
        )
        self.assertEqual(task.description, "Coletar depoimento de testemunha")
        self.assertEqual(task.status, "Pendente")

    def test_create_evidence(self):
        evidence = Evidence(
            evidence_id=7,
            type="Documento",
            description="Extrato bancário adulterado",
            collection_date=date(2023, 10, 2),
            collection_location="Escritório Central"
        )
        self.assertEqual(evidence.type, "Documento")
        self.assertEqual(evidence.collection_location, "Escritório Central")

    def test_create_expense(self):
        expense = Expense(
            expense_id=45,
            description="Passagem aérea",
            amount=1500.50,
            date=date(2023, 10, 3),
            type="Viagem"
        )
        self.assertEqual(expense.amount, 1500.50)
        self.assertEqual(expense.type, "Viagem")

    def test_create_invoice(self):
        invoice = Invoice(
            invoice_id=300,
            total_amount=5000.00,
            issue_date=date(2023, 10, 10),
            payment_status="Pendente"
        )
        self.assertEqual(invoice.total_amount, 5000.00)
        self.assertEqual(invoice.payment_status, "Pendente")

    def test_create_field_activity(self):
        activity = FieldActivity(
            activity_id=1,
            description="Vigilância na residência do suspeito",
            execution_date=date(2023, 10, 12),
            location="Rua das Flores, 123",
            observations="Nenhuma movimentação suspeita até o momento."
        )
        self.assertEqual(activity.description, "Vigilância na residência do suspeito")
        self.assertEqual(activity.location, "Rua das Flores, 123")

    def test_create_client(self):
        client = Client(
            client_id=50,
            name="Carlos Silva",
            email="carlos.silva@email.com",
            phone=11988887777,
            address="Rua das Palmeiras, 45"
        )
        self.assertEqual(client.client_id, 50)
        self.assertEqual(client.name, "Carlos Silva")
        self.assertEqual(client.email, "carlos.silva@email.com")
        self.assertEqual(client.phone, 11988887777)
        self.assertEqual(client.address, "Rua das Palmeiras, 45")

    def test_create_back_office_analyst(self):
        analyst = BackOfficeAnalyst(
            user_id=201,
            name="Mariana Costa",
            email="mariana.costa@investigacao.com",
            password="senha_forte",
            phone=11977776666,
            access_level="Analista",
            sector="Financeiro",
            responsibility_level="Alto"
        )
        # Testa atributos herdados de User
        self.assertEqual(analyst.user_id, 201)
        self.assertEqual(analyst.name, "Mariana Costa")
        self.assertEqual(analyst.access_level, "Analista")
        # Testa atributos próprios de BackOfficeAnalyst
        self.assertEqual(analyst.sector, "Financeiro")
        self.assertEqual(analyst.responsibility_level, "Alto")

    def test_create_head_of_investigation(self):
        head = HeadOfInvestigation(
            user_id=301,
            name="Roberto Almeida",
            email="roberto.almeida@investigacao.com",
            password="senha_maxima",
            phone=11966665555,
            access_level="Chefe",
            department="Departamento de Fraudes",
            secrecy_level="Ultra Secreto"
        )
        # Testa atributos herdados de User
        self.assertEqual(head.name, "Roberto Almeida")
        self.assertEqual(head.access_level, "Chefe")
        # Testa atributos próprios de HeadOfInvestigation
        self.assertEqual(head.department, "Departamento de Fraudes")
        self.assertEqual(head.secrecy_level, "Ultra Secreto")

    def test_create_investigator(self):
        investigator = Investigator(
            user_id=401,
            name="Fernanda Lima",
            email="fernanda.lima@investigacao.com",
            password="senha_segura",
            phone=11955554444,
            access_level="Investigador",
            registration_id=98765,
            area_of_expertise="Crimes Cibernéticos"
        )
        # Testa atributos herdados de User
        self.assertEqual(investigator.name, "Fernanda Lima")
        self.assertEqual(investigator.email, "fernanda.lima@investigacao.com")
        # Testa atributos próprios de Investigator
        self.assertEqual(investigator.registration_id, 98765)
        self.assertEqual(investigator.area_of_expertise, "Crimes Cibernéticos")

    def test_create_forensic_expert(self):
        expert = ForensicExpert(
            user_id=501,
            name="Dr. Paulo Mendes",
            email="paulo.mendes@investigacao.com",
            password="senha_pericial",
            phone=11944443333,
            access_level="Perito",
            specialty="Balística",
            professional_license="CRM-12345"
        )
        # Testa atributos herdados de User
        self.assertEqual(expert.name, "Dr. Paulo Mendes")
        self.assertEqual(expert.access_level, "Perito")
        # Testa atributos próprios de ForensicExpert
        self.assertEqual(expert.specialty, "Balística")
        self.assertEqual(expert.professional_license, "CRM-12345")

if __name__ == '__main__':
    # Executa os testes unitários
    print("Executando testes de criação de classes...")
    unittest.main()