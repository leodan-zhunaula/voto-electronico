"""Esqueleto de integracion: se activa cada prueba cuando exista su servicio."""
import pytest

pendiente = pytest.mark.skip(reason="TODO: servicio no implementado")


@pendiente
def test_t01_doble_habilitacion_simultanea():
    """Dado un elector elegible; dos POST a la vez -> {201, 409} y una sola fila. CA-02"""


@pendiente
def test_t02_sin_vinculo_ni_hash_en_logs():
    """Votar, duplicar y revisar BD y logs. CA-03"""


@pendiente
def test_t03_reintento_identico():
    """201 y despues 200; mismas filas. CA-04"""


@pendiente
def test_t04_mismo_token_otro_payload():
    """Mesa abierta: 409. Mesa cerrada: 200 sin cambios. CA-04"""


@pendiente
def test_t05_voto_durante_el_cierre():
    """Entra antes del snapshot o 409; el hash recalculado coincide. CA-05"""


@pendiente
def test_t06_multiseleccion():
    """validos cuenta papeletas y marcas_validas cuenta marcas. CA-05"""


@pendiente
def test_t07_escrutinio_con_mesa_abierta():
    """404. CA-11"""


@pendiente
def test_t08_auto_aprobacion():
    """Con rol REVISOR, quien cargo el acta, concilio o corrigio (operador_sub) -> 403 AMBITO_NO_AUTORIZADO
    al revisar, resolver o verificar firmas, sin cambios de estado. CA-09"""


@pendiente
def test_t09_cierre_con_discrepancia():
    """409 CIERRE_BLOQUEADO y outbox vacio. CA-07, CA-09"""


@pendiente
def test_t10_evento_reenviado_tras_reinicio():
    """201, luego 200 duplicado=true; total 140. CA-10"""


@pendiente
def test_t11_dependencia_caida():
    """503 y ningun estado de aprobacion. RNF-08"""


@pendiente
def test_t12_papeletas_repetidas_faltantes_o_ajenas():
    raise NotImplementedError


@pendiente
def test_t13_exceso_de_marcas_u_opcion_ajena():
    raise NotImplementedError


@pendiente
def test_t14_clasificacion_en_cabina():
    raise NotImplementedError


@pendiente
def test_t15_sufragio_atomico():
    raise NotImplementedError


@pendiente
def test_t16_cierre_no_agrupa_marcas():
    raise NotImplementedError


@pendiente
def test_t17_invariantes_por_papeleta():
    raise NotImplementedError


@pendiente
def test_t18_anular_una_papeleta_no_afecta_las_demas():
    raise NotImplementedError


@pendiente
def test_t19_constancia_participo():
    raise NotImplementedError


@pendiente
def test_t20_botones_nulo_y_blanco():
    raise NotImplementedError


@pendiente
def test_t21_confirmacion_y_salida_limpia():
    raise NotImplementedError


@pendiente
def test_t22_imagenes_de_papeleta():
    raise NotImplementedError


@pendiente
def test_t23_carga_de_mesas_config():
    raise NotImplementedError


@pendiente
def test_t24_habilitaciones_sin_orden_de_firma():
    raise NotImplementedError


@pendiente
def test_t25_version_obsoleta_descartada():
    raise NotImplementedError


@pendiente
def test_t26_identity_cae_tras_confirmar_ballot():
    """Repetir deja SUFRAGIO_CERRADO y no entran votos nuevos. CA-05"""


@pendiente
def test_t27_ballot_caido_al_cerrar():
    """503, sigue ABIERTA y sin habilitaciones ni primeras firmas. RNF-08"""


@pendiente
def test_t28_habilitacion_concurrente_con_cierre():
    """Entra antes o 409. CA-05"""


@pendiente
def test_t29_reenvio_identico_de_version_reemplazada():
    """v1, v2 y otra vez v1 identica -> 200 duplicado, totales de v2; igual por GET /eventos. CA-10"""


@pytest.mark.skip(reason="TODO: servicio no implementado")
def test_t30_firmas_simultaneas():
    """Una sola emision; mismo mensaje, misma firma. CA-02"""


@pytest.mark.skip(reason="TODO: servicio no implementado")
def test_t31_reintento_n8_durante_el_cierre():
    """200 misma firma; tras SUFRAGIO_CERRADO, 409. CA-05"""


@pytest.mark.skip(reason="TODO: servicio no implementado")
def test_t32_codigos_de_cabina():
    """Unicidad, regeneracion y 429 con Retry-After. CA-02"""


@pytest.mark.skip(reason="TODO: servicio no implementado")
def test_t33_ambito_por_rol():
    """401 si el token no cumple el schema; 403 si es de otra mesa. CA-11"""
