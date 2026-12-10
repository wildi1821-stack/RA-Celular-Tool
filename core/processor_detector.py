"""Conservative SoC identification from reported Android properties."""
import json
from pathlib import Path
CATALOG = json.loads((Path(__file__).resolve().parents[1]/'database'/'processors.json').read_text(encoding='utf-8'))
def identify(info):
    matches = {str(info.get(k) or '').strip().upper() for k in ('soc','platform')} & CATALOG.keys()
    families = {CATALOG[k] for k in matches}
    return {'reported_soc':info.get('soc'),'reported_platform':info.get('platform'),'catalog_matches':sorted(matches),'family':next(iter(families)) if len(families)==1 else None,'status':'conflict' if len(families)>1 else 'catalog_match' if matches else 'unknown'}
