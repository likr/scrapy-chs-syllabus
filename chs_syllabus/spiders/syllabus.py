import scrapy


class SyllabusSpider(scrapy.Spider):
    name = 'syllabus'
    allowed_domains = ['syllabus.chs.nihon-u.ac.jp']

    def __init__(self, year=None, *args, **kwargs):
        super().__init__(*args, **kwargs)
        if year is not None:
            self.years = [int(year)]
        else:
            self.years = list(range(2013, 2027))

    async def start(self):
        ids = [1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16, 17, 18, 22, 23, 24, 25, 26, 27, 28, 29, 30, 31, 32, 33, 34, 35, 36, 37, 38, 39, 40]
        for year in self.years:
            for id in ids:
                if year == 2026:
                    url = f'https://syllabus.chs.nihon-u.ac.jp/op/list1_{id}.html'
                else:
                    url = f'https://syllabus.chs.nihon-u.ac.jp/{year}/op/list1_{id}.html'
                yield scrapy.Request(url, callback=self.parse, meta={'year': year})

    def parse(self, response):
        year = response.meta['year']
        for href in response.css('#Main > div.Contents.br_clear > div > table > tbody > tr > td:nth-child(1) > a::attr(href)'):
            url = response.urljoin(href.get())
            yield scrapy.Request(url, callback=self.parse_item, meta={'year': year})

    def parse_item(self, response):
        year = response.meta['year']
        record = {}
        fields = zip(
            response.css('.table_1 th, table:nth-child(4) td.norm'),
            response.css('.table_1 td, table:nth-child(4) td.norm + td')
        )
        for key, value in fields:
            key = ' '.join(key.css('*::text').get().strip().split())
            value = ' '.join(value.css('*::text').get().strip().split())
            record[key] = value
        record['授業計画'] = []
        for value in response.css('table:nth-child(3) td.number + td'):
            value = ' '.join(value.css('*::text').get().strip().split())
            record['授業計画'].append(value)
        record['年度'] = year
        yield record
