import json
from pathlib import Path

from django.core.management.base import BaseCommand

from proposal.models import LiteraturePaper


class Command(BaseCommand):
    help = 'Loads the bundled literature corpus (proposal/data/papers.json) into the database.'

    def handle(self, *args, **options):
        data_path = Path(__file__).resolve().parent.parent.parent / 'data' / 'papers.json'
        with open(data_path) as f:
            papers = json.load(f)

        created = 0
        for p in papers:
            _, was_created = LiteraturePaper.objects.get_or_create(
                title=p['title'],
                defaults={
                    'authors': p['authors'], 'year': p['year'], 'doi': p.get('doi', ''),
                    'domain': p['domain'], 'abstract': p['abstract'],
                },
            )
            if was_created:
                created += 1

        self.stdout.write(self.style.SUCCESS(
            f'Loaded literature corpus: {created} new paper(s) added '
            f'({LiteraturePaper.objects.count()} total in database).'
        ))
