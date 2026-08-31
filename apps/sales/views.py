from django.contrib.auth.decorators import login_required
from django.http import HttpResponse, HttpResponseNotFound
from django.shortcuts import get_object_or_404

from apps.sales.models import Invoice
from apps.sales.pdf import generate_invoice_pdf


@login_required
def invoice_pdf_view(request, pk):
    """Streams a freshly generated PDF for the given invoice (view or download)."""
    invoice = get_object_or_404(Invoice, pk=pk)
    pdf_bytes = generate_invoice_pdf(invoice)
    response = HttpResponse(pdf_bytes, content_type="application/pdf")
    disposition = "inline" if request.GET.get("view") else "attachment"
    response["Content-Disposition"] = f'{disposition}; filename="{invoice.invoice_number}.pdf"'
    return response
