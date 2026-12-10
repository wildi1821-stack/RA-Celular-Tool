def assess(manufacturer, model, android):
    pixel = manufacturer.strip().lower() == 'google' and model.strip().lower().startswith('pixel ')
    version = android.strip().split('.')[0]
    return {'google_pixel': pixel, 'android': android, 'version_reportada': pixel and version in ('14', '15'), 'compatibilidad_unlock_verificada': False, 'nota': 'Android 14/15 reportados; no garantiza compatibilidad ni liberación.'}
