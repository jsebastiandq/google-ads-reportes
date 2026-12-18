# Problemas comunes

| Síntoma | Causa probable | Solución |
|---|---|---|
| Las herramientas `google-ads` no aparecen en `/mcp` | Falta `pipx`, o el plugin no está habilitado | `brew install pipx && pipx ensurepath`, reinicia la terminal y Claude Code. Revisa `/plugin`. |
| El servidor no arranca: `python` es menor que 3.11 | pipx usa un Python antiguo | `brew install python@3.12` y luego `export PIPX_DEFAULT_PYTHON=$(brew --prefix python@3.12)/bin/python3.12` en `~/.zshrc` |
| `DefaultCredentialsError` / `Could not automatically determine credentials` | No hay ADC | `gcloud auth application-default login --scopes=https://www.googleapis.com/auth/adwords,https://www.googleapis.com/auth/cloud-platform --client-id-file=<client.json>` |
| `invalid_grant` / `Token has been expired or revoked` | El ADC expiró o se revocó | Repite el login anterior. |
| `ACCESS_TOKEN_SCOPE_INSUFFICIENT` | El login se hizo sin el scope `adwords` | Repite el login con **los dos scopes**. |
| `AuthorizationError.CLOUD_PROJECT_NOT_APPROVED_FOR_PRODUCTION` | El proyecto GCP solo tiene *Test access* | Pide el nivel de acceso Explorer o Basic para el proyecto (en el Centro de API del MCC), o prueba con una cuenta de prueba. |
| `USER_PERMISSION_DENIED` | El usuario de Google no tiene acceso a esa cuenta a través del MCC | Revisa que `GOOGLE_ADS_LOGIN_CUSTOMER_ID` sea el MCC correcto y que tu usuario tenga acceso en Google Ads. |
| `CUSTOMER_NOT_FOUND` / `INVALID_CUSTOMER_ID` | El ID tiene guiones o es incorrecto | Usa 10 dígitos sin guiones. |
| Claude Desktop no muestra `google-ads` | No se reinició por completo, o el instalador no terminó | Cierra Claude Desktop del todo (Mac: Cmd+Q; Windows: bandeja → Quit) y ábrelo. Si sigue igual, repite el instalador. |
| "Acceso bloqueado" / `org_internal` durante el login | La pantalla de consentimiento del proyecto sigue Interna | El administrador debe publicarla como Externa (`docs/guia-administrador.md`). |
| Durante el login: "Acceso bloqueado: la app no completó la verificación" | La app OAuth está en modo *Prueba*, o el Workspace de la persona bloquea apps no verificadas | El administrador revisa en `docs/guia-administrador.md` la sección para publicarla como Externa. Si es una cuenta de Workspace con apps de terceros restringidas, su administrador de Workspace debe marcar el ID de cliente como *De confianza*. |
| El login caduca cada 7 días | La app OAuth sigue en modo *Prueba* | El administrador debe publicarla **En producción** (`docs/guia-administrador.md`). |
| `SERVICE_DISABLED` | La Google Ads API no está habilitada en el proyecto | El administrador la habilita en **APIs y servicios → Biblioteca** del proyecto. |
| `PROHIBITED_*` / `UNRECOGNIZED_FIELD` en `search_search` | El campo es incompatible con el recurso | Usa `metadata_get_resource_metadata` con ese recurso y ajusta la consulta. |
