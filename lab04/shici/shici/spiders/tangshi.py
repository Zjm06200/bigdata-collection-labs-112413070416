import scrapy
from shici.items import ShiciItem


class TangshiSpider(scrapy.Spider):
    name = "tangshi"
    allowed_domains = ["www.bspider.top"]
    start_urls = ["http://www.bspider.top/gushiwen/ts"]

    def parse(self, response):
        rows = response.xpath("//div[@class='typecont']/span")[:10]
        for row in rows:
            item = ShiciItem()
            item["name"] = row.xpath("a/text()").get()
            author = row.xpath("text()").get()
            if author is not None:
                author = author.replace("(", "").replace(")", "")
            item["author"] = author

            # 取相对链接，补上域名，发详情请求，把当前item随请求带过去
            url = row.xpath("a/@href").get()
            url = "http://www.bspider.top" + url
            yield scrapy.Request(
                url,
                meta={"kk": item},
                callback=self.parse_detail,
            )

    def parse_detail(self, response):
        # 从这条请求的meta里取回列表页创建的item
        item = response.meta["kk"]

        # string(...)取contson容器的全部文字，包含<br>前后两句
        content = response.xpath("string(//div[@class='contson'])").get()
        if content is not None:
            content = content.replace("\n", "").replace(" ", "")
            item["content"] = content

        # 完整Item只在这里输出一次
        yield item
