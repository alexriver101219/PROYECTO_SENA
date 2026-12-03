"""Empaqueta la revisión de nómina sin alterar los resultados históricos de calidad.

Recibe el PowerPoint validado y el render de su diapositiva 13 corregida.
Las rutas públicas permanecen estables.
"""
import argparse
import hashlib
import io
import json
import re
import shutil
import subprocess
import sys
import zipfile
from pathlib import Path

from pypdf import PdfReader, PdfWriter
from reportlab import rl_config
from reportlab.pdfgen import canvas
from reportlab.lib.utils import ImageReader

ROOT = Path(__file__).resolve().parent.parent
PUBLIC = ROOT / 'docs/presentacion/2026-11-15'
OUT = ROOT / 'output/presentacion'
UPDATE = ROOT / 'docs/actualizaciones/2026-12-02'
REVISION = '2026-12-02'


def digest(file):
    return hashlib.sha256(file.read_bytes()).hexdigest()


def write_json(file, value):
    file.write_text(json.dumps(value, ensure_ascii=False, indent=2) + '\n', encoding='utf-8', newline='\n')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--pptx', type=Path, required=True)
    parser.add_argument('--slide-image', type=Path, required=True)
    args = parser.parse_args()
    for file in [args.pptx, args.slide_image]:
        assert file.resolve().is_relative_to(ROOT) and file.is_file()
    with zipfile.ZipFile(args.pptx) as package:
        parts = [name for name in package.namelist() if re.fullmatch(r'ppt/slides/slide\d+\.xml', name)]
        assert len(parts) == 22
        text = '\n'.join(package.read(name).decode() for name in package.namelist() if name.endswith('.xml'))
        assert '1.739.130' in text and '69.565 cada una' in text
        assert not re.search(r'1\.666\.666|33\.333|2\s*%', text)

    # Mantener las otras 21 páginas y sus enlaces exactamente como estaban.
    old = PdfReader(PUBLIC / 'SESHA-sustentacion-final.pdf')
    assert len(old.pages) == 22
    replacement = io.BytesIO()
    rl_config.useA85 = False
    page = canvas.Canvas(replacement, pagesize=(960, 540), pageCompression=1)
    page.drawImage(ImageReader(str(args.slide_image)), 0, 0, width=960, height=540)
    page.showPage()
    page.save()
    writer = PdfWriter()
    for index, original in enumerate(old.pages):
        writer.add_page(PdfReader(replacement).pages[0] if index == 12 else original)
    writer.add_metadata({'/Title': 'SESHA APP - Presentación, nómina revisada al 02/12/2026',
                         '/Author': 'Alexander Rivera Sánchez',
                         '/Subject': 'Salud 4 % y pensión 4 % en cada quincena, netos conservados'})
    pdf_output = OUT / 'SESHA-sustentacion-actualizada-final.pdf'
    writer.write(pdf_output)
    pptx_output = OUT / 'SESHA-sustentacion-actualizada-final.pptx'
    shutil.copy2(args.pptx, pptx_output)
    shutil.copy2(pdf_output, PUBLIC / 'SESHA-sustentacion-final.pdf')
    shutil.copy2(pptx_output, PUBLIC / 'SESHA-sustentacion-final.pptx')

    guide = (PUBLIC / 'guia-ensayo.html').read_text(encoding='utf-8')
    guide = guide.replace('1.666.666', '1.739.130').replace('33.333', '69.565')
    guide = guide.replace('Las tasas del 2 % cada una son la configuración solicitada para este comprobante y no sustituyen una liquidación legal de aportes.',
        'Desde la corrección del 02/12/2026, salud y pensión son del 4 % cada una sobre el devengado de ambas quincenas. Las deducciones suman 139.130 y el neto se mantiene en 1.600.000.')
    guide = guide.replace('Fecha de preparación: 15 de noviembre de 2026.',
        'Preparación original: 15 de noviembre de 2026. Revisión de nómina: 2 de diciembre de 2026.')
    assert not re.search(r'1\.666\.666|33\.333|2\s*%', guide)
    (PUBLIC / 'guia-ensayo.html').write_text(guide, encoding='utf-8', newline='\n')

    with zipfile.ZipFile(PUBLIC / 'SESHA-paquete-exposicion.zip') as previous:
        readme = previous.read('SESHA-exposicion/LEEME-EXPOSICION.txt').decode('utf-8')
    revision_note = 'Revisión de nómina 02/12/2026: salud 4 % y pensión 4 % por quincena, conservando los netos acordados.\n'
    if revision_note not in readme:
        readme += '\n' + revision_note
    (OUT / 'LEEME-EXPOSICION.txt').write_text(readme, encoding='utf-8', newline='\n')
    with zipfile.ZipFile(OUT / 'SESHA-paquete-exposicion.zip', 'w', zipfile.ZIP_DEFLATED) as package:
        for name in ['SESHA-sustentacion-final.pptx', 'SESHA-sustentacion-final.pdf', 'guia-ensayo.html']:
            package.write(PUBLIC / name, 'SESHA-exposicion/' + name)
        package.writestr('SESHA-exposicion/LEEME-EXPOSICION.txt', readme)
    shutil.copy2(OUT / 'SESHA-paquete-exposicion.zip', PUBLIC / 'SESHA-paquete-exposicion.zip')

    security = json.loads((PUBLIC / 'revision-seguridad.json').read_text(encoding='utf-8'))
    security['payrollUpdate'] = {'date': REVISION, 'pdfSha256': digest(pdf_output),
        'pptxSha256': digest(pptx_output), 'contentSlidesUpdated': [13], 'healthPercent': 4, 'pensionPercent': 4}
    write_json(PUBLIC / 'revision-seguridad.json', security)
    manifest = json.loads((PUBLIC / 'archivos.json').read_text(encoding='utf-8'))
    manifest['revisionDate'] = REVISION
    manifest['revision'] = 'Nómina: salud 4 % y pensión 4 % en cada quincena'
    manifest['files'] = [{'file': file.name, 'bytes': file.stat().st_size, 'sha256': digest(file)}
                         for file in sorted(PUBLIC.iterdir()) if file.name != 'archivos.json']
    write_json(PUBLIC / 'archivos.json', manifest)

    # Copias locales con sus nombres únicos y enlaces locales consistentes.
    subprocess.run([sys.executable, str(ROOT / 'qa/prepare-local-presentation.py')], check=True)
    files = [ROOT / 'docs/informes/2026-11-15/informe-tecnico-consolidado-sesha.pdf',
             ROOT / 'docs/manual/2026-11-15/manual-usuario-sesha.pdf',
             *[PUBLIC / item['file'] for item in manifest['files']], PUBLIC / 'archivos.json',
             ROOT / 'docs/informes/2026-11-15/documento.json',
             ROOT / 'docs/manual/2026-11-15/verificacion-entrega.json']
    documents = {'revisionDate': REVISION, 'healthPercent': 4, 'pensionPercent': 4,
        'monthlyNetAssignmentsUnchanged': True, 'files': [
            {'file': file.relative_to(ROOT / 'docs').as_posix(), 'bytes': file.stat().st_size, 'sha256': digest(file)} for file in files],
        'historicalQualityResults': 'Las campañas de k6, ZAP y pruebas HTTP conservan sus fechas y resultados originales. No se repitieron para esta revisión documental.'}
    write_json(UPDATE / 'documentos.json', documents)
    proof = json.loads((UPDATE / 'verificacion.json').read_text(encoding='utf-8'))
    proof['historicalDocuments'] = 'Informe técnico, manual, presentación, notas y guía corregidos al 02/12/2026. Los anexos históricos y resultados de calidad conservan sus fechas originales.'
    proof['documentRevision'] = {'date': REVISION, 'manifest': 'documentos.json', 'publicFileCount': len(files),
        'technicalReportPages': 46, 'manualPages': 12, 'presentationSlides': 22, 'offlinePackageUpdated': True}
    write_json(UPDATE / 'verificacion.json', proof)
    print(json.dumps({'documentsUpdated': len(files), 'manifest': str(UPDATE / 'documentos.json')}))


if __name__ == '__main__':
    main()
