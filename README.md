# vcf2csv
This is my vcf to csv converter. There are many like it, but this one is mine.

It converts an Apple Contacts VCF export into a CSV of mailing addresses.

## Running

The script declares its own Python version and dependencies
([PEP 723](https://peps.python.org/pep-0723/) inline metadata), so with
[uv](https://docs.astral.sh/uv/) installed you can run it directly; no
virtualenv setup required:

```sh
./vcf2csv.py contacts.vcf > addresses.csv
```

On first run, uv fetches a suitable Python and installs `vobject` into a
cached environment; later runs reuse it.

To use it from anywhere, put it on your `PATH`, e.g.:

```sh
ln -s "$PWD/vcf2csv.py" ~/bin/vcf2csv
```

## Options

- `--fields` — columns to output, any of: `name addr1 addr2 street extended
  city region code country` (default: `name addr1 addr2 city region code
  country`)
- `--skip-country` — blank out the country when it matches this value
  (default: `United States`)
  Since `--fields` takes multiple values, put it after the filename or end
  it with `--`: `./vcf2csv.py --fields name city -- contacts.vcf`
- Use `-` as the filename to read from stdin.

Warnings (contacts skipped for a missing organization, missing addresses) are
printed to stderr, so they won't end up in the CSV.
