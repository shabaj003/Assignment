from __future__ import annotations

from pathlib import Path

from app.domain.enums import DocumentType
from app.infrastructure.templates.loader import TemplateLoader


def test_template_loader_reads_invoice_template(template_dir: Path) -> None:
    loader = TemplateLoader(template_dir=template_dir)
    template = loader.load(DocumentType.INVOICE)
    assert template.doc_type == DocumentType.INVOICE
    assert "total_amount" in template.default_output_fields
    assert "invoice_number" in template.regex_patterns
