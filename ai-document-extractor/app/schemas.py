from pydantic import BaseModel, Field


class InvoiceData(BaseModel):
    invoice_number: str = Field(..., description="Номер счёта/инвойса")
    invoice_date: str = Field(..., description="Дата счёта, как указана в документе")
    vendor_name: str = Field(..., description="Название поставщика/продавца")
    total_amount: float = Field(..., description="Итоговая сумма к оплате")
    currency: str = Field(..., description="Код или название валюты, например RUB, USD, EUR")
    due_date: str | None = Field(None, description="Срок оплаты, если указан в документе")


class ResumeData(BaseModel):
    full_name: str = Field(..., description="ФИО кандидата")
    email: str | None = Field(None, description="Email кандидата, если указан")
    phone: str | None = Field(None, description="Телефон кандидата, если указан")
    skills: list[str] = Field(default_factory=list, description="Ключевые навыки кандидата")
    years_experience: float | None = Field(None, description="Общий стаж в годах, если можно определить")
    education: list[str] = Field(default_factory=list, description="Учебные заведения / полученное образование")


class ContractData(BaseModel):
    contract_number: str | None = Field(None, description="Номер договора, если указан")
    parties: list[str] = Field(default_factory=list, description="Стороны договора")
    effective_date: str | None = Field(None, description="Дата вступления в силу")
    term: str | None = Field(None, description="Срок действия договора, как указан в тексте")
    subject: str = Field(..., description="Краткое описание предмета договора")


DOC_TYPE_SCHEMAS: dict[str, type[BaseModel]] = {
    "invoice": InvoiceData,
    "resume": ResumeData,
    "contract": ContractData,
}


class ExtractResponse(BaseModel):
    doc_type: str
    data: dict


class DocTypesResponse(BaseModel):
    doc_types: list[str]


class HealthResponse(BaseModel):
    status: str = "ok"
