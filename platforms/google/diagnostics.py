from .compatibility import assess

def summarize(properties):
    return assess(properties.get('ro.product.manufacturer', ''), properties.get('ro.product.model', ''), properties.get('ro.build.version.release', ''))
