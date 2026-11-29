# Pasar la web a systemplas.com

La web se publica hoy en https://josemidev1-code.github.io/SystemPlas/. El dominio final confirmado es **systemplas.com**, pero el cambio solo debe hacerse cuando el DNS apunte a GitHub Pages: si los canonicals apuntan a un dominio que aún no sirve la web, Google indexa direcciones rotas.

## 1. DNS (en el proveedor donde esté contratado el dominio; lo confirma el cliente)

| Tipo | Nombre | Valor |
|---|---|---|
| A | @ | 185.199.108.153 |
| A | @ | 185.199.109.153 |
| A | @ | 185.199.110.153 |
| A | @ | 185.199.111.153 |
| CNAME | www | josemidev1-code.github.io |

Si el correo info@systemplas.com está en ese mismo dominio, **no tocar los registros MX ni TXT**: solo se cambian A y www.

## 2. Web

1. En `build.py`, poner `SITE_DOMAIN = "systemplas.com"`.
2. `python3 build.py && python3 -m unittest discover -s tests -q` (se generan CNAME, canonicals, sitemap, Open Graph y datos estructurados con el dominio nuevo).
3. Commit y push a `main`.
4. GitHub → Settings → Pages → Custom domain: `systemplas.com`, y marcar **Enforce HTTPS** cuando aparezca disponible.

## 3. Buscadores

Con acceso del propietario: alta del dominio en Google Search Console (verificación DNS TXT) y envío de `https://systemplas.com/sitemap.xml`. La dirección antigua de github.io redirige sola al dominio propio.
