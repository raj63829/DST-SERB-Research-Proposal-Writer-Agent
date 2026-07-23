from django.contrib import admin

from .models import (LiteraturePaper, LiteratureSearch, Proposal, Research,
                      ResearchGap, SearchResult)

admin.site.register(Research)
admin.site.register(LiteraturePaper)
admin.site.register(LiteratureSearch)
admin.site.register(SearchResult)
admin.site.register(ResearchGap)
admin.site.register(Proposal)
