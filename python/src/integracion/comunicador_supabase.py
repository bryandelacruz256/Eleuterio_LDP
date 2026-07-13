from config.supabase_client import get_supabase_client, is_supabase_configured, SUPABASE_URL, SUPABASE_SERVICE_KEY
import json
import urllib.request
import urllib.parse
import ssl


class ComunicadorSupabase:
    """Adapter para Supabase. Usa el cliente oficial si está disponible; si no, usa la REST API simple basada en HTTP."""

    def __init__(self):
        self.client = None
        self.ready = False
        self.rest_mode = False
        self.base_url = None
        self.headers = None

        if is_supabase_configured():
            try:
                # intentar cliente oficial
                self.client = get_supabase_client()
                self.ready = True
                self.rest_mode = False
            except Exception:
                # Fallback: usar REST simple con urllib y la service role key
                if SUPABASE_URL and SUPABASE_SERVICE_KEY:
                    self.base_url = SUPABASE_URL.rstrip('/')
                    self.headers = {
                        'Authorization': f'Bearer {SUPABASE_SERVICE_KEY}',
                        'apikey': SUPABASE_SERVICE_KEY,
                        'Content-Type': 'application/json'
                    }
                    self.ready = True
                    self.rest_mode = True
                else:
                    self.ready = False

    def esta_configurado(self):
        return self.ready

    def _rest_request(self, method, path, data=None, params=None):
        url = f"{self.base_url}/rest/v1/{path}"
        if params:
            qs = urllib.parse.urlencode(params)
            url = f"{url}?{qs}"
        body = None
        if data is not None:
            body = json.dumps(data).encode('utf-8')
        req = urllib.request.Request(url, data=body, method=method, headers=self.headers)
        try:
            with urllib.request.urlopen(req, timeout=15) as resp:
                raw = resp.read()
                text = raw.decode('utf-8') if raw else ''
                try:
                    return json.loads(text) if text else []
                except Exception:
                    return text
        except Exception as exc:
            # Reintentar sin verificación SSL si fue un error de certificado
            try:
                ctx = ssl._create_unverified_context()
                with urllib.request.urlopen(req, timeout=15, context=ctx) as resp:
                    raw = resp.read()
                    text = raw.decode('utf-8') if raw else ''
                    try:
                        return json.loads(text) if text else []
                    except Exception:
                        return text
            except Exception:
                raise RuntimeError(f"Supabase REST request failed: {exc}") from exc

    def obtener_cliente(self):
        if not self.ready:
            raise RuntimeError(
                "Supabase no está configurado o las dependencias no están instaladas."
            )
        if self.rest_mode:
            return None
        return self.client

    def leer_tabla(self, nombre_tabla, filtro='*'):
        if self.rest_mode:
            # Usar select simple (filtro debe ser '*' o columna list)
            select = filtro
            # Construir query para select
            params = {'select': select}
            data = self._rest_request('GET', nombre_tabla, params=params)
            # Devolver un objeto similar al cliente oficial con .data
            class R: pass
            r = R()
            r.data = data
            return r
        tabla = self.obtener_cliente().table(nombre_tabla)
        return tabla.select(filtro).execute()

    def insertar_registro(self, nombre_tabla, registro):
        if self.rest_mode:
            return self._rest_request('POST', nombre_tabla, data=[registro])
        tabla = self.obtener_cliente().table(nombre_tabla)
        return tabla.insert(registro).execute()

    def actualizar_registro(self, nombre_tabla, criterio, cambios):
        if self.rest_mode:
            # criterio: dict {col: val}
            # construir filtro eq
            filters = []
            for k, v in criterio.items():
                filters.append(f"{k}=eq.{urllib.parse.quote_plus(str(v))}")
            qs = '&'.join(filters)
            # PATCH with Prefer return=representation to get updated rows
            url_path = f"{nombre_tabla}?{qs}"
            return self._rest_request('PATCH', url_path, data=cambios)
        tabla = self.obtener_cliente().table(nombre_tabla)
        return tabla.update(cambios).match(criterio).execute()

    def eliminar_registro(self, nombre_tabla, criterio):
        if self.rest_mode:
            filters = []
            for k, v in criterio.items():
                filters.append(f"{k}=eq.{urllib.parse.quote_plus(str(v))}")
            qs = '&'.join(filters)
            url_path = f"{nombre_tabla}?{qs}"
            return self._rest_request('DELETE', url_path)
        tabla = self.obtener_cliente().table(nombre_tabla)
        return tabla.delete().match(criterio).execute()
