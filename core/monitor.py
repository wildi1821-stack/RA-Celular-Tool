"""Read-only polling of Windows PnP devices."""
from datetime import datetime, timezone
from copy import deepcopy

class Monitor:
    def __init__(self):
        self.previous = None

    def update(self, current):
        now = datetime.now(timezone.utc).isoformat()
        old = self.previous
        self.previous = deepcopy(current)
        if old is None:
            return [dict(event='initial', time=now, device=current[k]) for k in sorted(current)]
        events = []
        for kind, keys, source in [('connected',current.keys()-old.keys(),current),('disconnected',old.keys()-current.keys(),old),('changed', {k for k in current.keys() & old.keys() if current[k]!=old[k]},current)]:
            for k in sorted(keys):
                event = dict(event=kind,time=now,device=source[k])
                if kind=='changed': event['previous']=old[k]
                events.append(event)
        return events
