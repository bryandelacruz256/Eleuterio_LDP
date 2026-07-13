import os
from pathlib import Path

try:
    from dotenv import load_dotenv
except ImportError:
    load_dotenv = None


def _load_environment():
    current_file = Path(__file__).resolve()
    candidates = [
        current_file.parents[3] / '.env',
        current_file.parents[2] / '.env',
        current_file.parents[1] / '.env',
    ]

    for env_path in candidates:
        if env_path.exists():
            if load_dotenv:
                load_dotenv(dotenv_path=env_path, override=False)
            else:
                # Fallback: simple .env parser when python-dotenv is not installed
                try:
                    with open(env_path, 'r', encoding='utf-8') as f:
                        for line in f:
                            line = line.strip()
                            if not line or line.startswith('#'):
                                continue
                            if '=' not in line:
                                continue
                            key, val = line.split('=', 1)
                            key = key.strip()
                            val = val.strip().strip('"')
                            # Do not override existing env vars
                            os.environ.setdefault(key, val)
                except Exception:
                    pass
            break


_load_environment()

SUPABASE_URL = os.getenv('SUPABASE_URL', '').strip()
SUPABASE_SERVICE_KEY = os.getenv('SUPABASE_SERVICE_KEY', '').strip()
SUPABASE_ANON_KEY = os.getenv('SUPABASE_ANON_KEY', '').strip()


def is_supabase_configured():
    return bool(SUPABASE_URL and SUPABASE_SERVICE_KEY)


def get_supabase_client():
    if not is_supabase_configured():
        raise RuntimeError(
            'Supabase no está configurado. Configure SUPABASE_URL y SUPABASE_SERVICE_KEY en .env.'
        )

    try:
        from supabase import create_client
    except ImportError as exc:
        raise RuntimeError(
            'El paquete supabase no está instalado. Ejecute `pip install -r python/requirements.txt`.'
        ) from exc

    return create_client(SUPABASE_URL, SUPABASE_SERVICE_KEY)
