# Contributing

The list is maintained by hand. Changes go through pull requests to `main`.

## Add a domain

1. Add one record to `domains.json`. Use `category` `blocked` if the domain is filtered from inside Iran, `sanctioned` if the site itself blocks users in Iran, or both.
2. Format and validate:

   ```
   python -m pip install -r requirements.txt
   python scripts/format.py
   python scripts/validate.py
   python -m unittest discover -s tests
   ```

3. Open a pull request. Describe why the domain belongs in the list and link a source, such as a measurement, a news report or a notice from the service.

If you cannot open a pull request, use the [domain report form](https://github.com/MatinGhanbari/restricted-domains/issues/new?template=report-domain.yml).

## Remove a domain

Open a pull request that deletes the record and give the reason, for example that the domain was unblocked. The history stays in git.

## Rules checked by CI

- The file matches `schema/domains.schema.json`.
- `added` is a real date in `YYYY-MM-DD` form.
- Each domain appears once.
- No entry is redundant: a domain is rejected when a parent domain is already listed with suffix match and shares at least one category.

`scripts/format.py` sorts records by domain and normalizes them. Sorting is not required by CI.

Generated files are built by the release workflow. Do not commit `dist/`.
