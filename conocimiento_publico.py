"""PROMETEUS HEALTH OS — Base de conocimiento pública
Fuentes: EAU, AUA, CENETEC/IMSS GPC, NOM-048
"""

def generar_plan_integrado(ipss_info: str = "") -> str:
    return f"""PLAN DE APOYO CLÍNICO INTEGRADO
Fuentes: EAU + AUA + CENETEC/IMSS GPC + NOM-048

=== EVALUACIÓN ===
• IPSS + QoL: {ipss_info or 'No reportado'}
• Tacto rectal, uroanálisis, RPM/PVR
• PSA según indicación

=== MANEJO SEGÚN GUÍAS ===
1. Conservador: educación, restricción hídrica nocturna, doble vaciado, actividad física
2. α1-bloqueador: primera línea en moderado-severo
3. 5-ARI: si volumen >40 mL (EAU) o >30 cc / PSA elevado
4. Combinación α1 + 5-ARI: riesgo de progresión
5. Seguimiento: IPSS + RPM en 4-6 semanas

=== CAPA FUNCIONAL ===
Sueño, actividad física, control de peso, MSQ.

NOTA: Apoyo a decisión. El médico valida y firma.
"""

def generar_formatos_documentos(nombre: str = "PACIENTE", folio: str = "URO-XXXX") -> str:
    return f"""
FORMATOS CLÍNICOS — UROCLINIC Dr. Jovani Torres
Av. Allende Oriente 139, Hospital Grinker, Torreón
Cédulas: 7769599 / 11068744

[1] ORDEN DE LABORATORIO
Folio: {folio} | Paciente: {nombre}
☐ BH, QS, Perfil lipídico, APE, EGO, USG renal y vesical con RPM

[2] RECETA MÉDICA
Folio: {folio} | Paciente: {nombre}
Rp/ _______________________________

[3] AUTORIZACIÓN DE PROCEDIMIENTO
Paciente: {nombre}
Procedimiento: _______________________
Firma paciente: __________  Firma médico: __________

[4] CONSENTIMIENTO INFORMADO
He recibido información clara. Firma: __________

[5] RESUMEN EJECUTIVO
Folio: {folio} | Paciente: {nombre}
Plan: _______________________________

NOTA: Formatos de apoyo. El médico completa y firma.
"""
