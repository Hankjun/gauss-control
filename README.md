# Gauss Control

Primary website: https://www.gauss-control.net/

GitHub Pages publishes the `main` branch root with HTTPS enforced.
The static files contain English, Chinese and Spanish editions and 22 product videos.

## Search indexing

The primary site's corporate pages, application guides, product pages, process
guides, technical articles, and news pages allow indexing. The sitemap lists
their canonical URLs and includes language alternates when the equivalent pages
exist and link back to each other. Retired design URLs redirect to About. Those redirects and the error pages stay
`noindex, follow`. The secondary Sites publication uses `noindex` and points
canonical URLs to the primary domain.

After updating website files, reapply and validate the policy:

    python3 scripts/apply_seo_policy.py . --mode primary

After updating products, processes, applications, or related articles, rebuild
the contextual links with `python3 scripts/related_links.py .`.

Keep CNAME and relative internal URLs when publishing from GitHub Pages.
The contact form submits to Formspree. Update last-modified on substantial product revisions before regenerating the sitemap.
