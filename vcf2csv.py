#!/usr/bin/env -S uv run --script
# /// script
# requires-python = ">=3.15"
# dependencies = ["vobject"]
# ///

import sys
import argparse
import csv

import vobject

FIELDS = [
    "name",
    "addr1",
    "addr2",
    "street",
    "extended",
    "city",
    "region",
    "code",
    "country",
]
ADDRESS_PARTS = ["street", "extended", "city", "region", "code", "country"]


def warn(msg):
    print(msg, file=sys.stderr)


def describe(vcard):
    "a short human-readable label for a vcard, for error messages"
    try:
        return vcard.fn.value
    except AttributeError:
        return "(unnamed contact)"


class Recipient:
    def __init__(self, vcard):
        self.vcard = vcard
        try:
            self.name = vcard.org.value[0].strip()
        except (AttributeError, KeyError, IndexError):
            self.name = ""
        if not self.name:
            raise ValueError(f'{describe(vcard)} is missing "org"')

        for part in ADDRESS_PARTS:
            setattr(self, part, "")
        try:
            address = vcard.adr.value
        except AttributeError:
            warn(f'{self.name} is missing "adr"')
        else:
            for part in ADDRESS_PARTS:
                setattr(self, part, getattr(address, part, "") or "")

        # vobject may give us a list for multi-valued components
        for part in ADDRESS_PARTS:
            value = getattr(self, part)
            if isinstance(value, list):
                setattr(self, part, "\n".join(value))

        lines = self.street.split("\n")
        self.addr1 = lines[0]
        self.addr2 = ", ".join(lines[1:])

    def __str__(self):
        return self.name

    def writerow(self, dictwriter):
        "given a dictwriter, write a csv row"
        dictwriter.writerow(self.__dict__)

    def skip_country(self, country):
        "empty out the country if it equals the passed-in country"
        if self.country == country:
            self.country = ""

    @classmethod
    def all(cls, f):
        stuff = list()
        for c in vobject.readComponents(f):
            try:
                stuff.append(cls(c))
            except ValueError as err:
                warn(f"skipping: {err}")
        return stuff


def cli():
    p = argparse.ArgumentParser(description="convert apple VCF into CSV")
    p.add_argument("contacts", help="path to a .vcf file, or - for stdin")
    p.add_argument(
        "--fields",
        nargs="*",
        choices=FIELDS,
        default=["name", "addr1", "addr2", "city", "region", "code", "country"],
    )
    p.add_argument("--skip-country", default="United States")
    return p


def main(args):
    p = cli()
    args = p.parse_args(args)
    if args.contacts == "-":
        peeps = Recipient.all(sys.stdin)
    else:
        with open(args.contacts, encoding="utf-8") as f:
            peeps = Recipient.all(f)
    writer = csv.DictWriter(
        sys.stdout, fieldnames=args.fields, extrasaction="ignore"
    )
    writer.writerow(dict([(f, f) for f in args.fields]))
    for p in peeps:
        p.skip_country(args.skip_country)
        p.writerow(writer)


if __name__ == "__main__":
    main(sys.argv[1:])
