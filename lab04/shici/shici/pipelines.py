import pymysql


class MySQLPipeline:
    def open_spider(self, spider):
        # 爬虫启动时建立一次连接，不为每一首诗重连
        host = spider.settings.get("MYSQL_DB_HOST")
        port = spider.settings.get("MYSQL_DB_PORT")
        dbname = spider.settings.get("MYSQL_DB_NAME")
        user = spider.settings.get("MYSQL_DB_USER")
        pwd = spider.settings.get("MYSQL_DB_PASSWORD")
        self.db_conn = pymysql.connect(
            host=host, port=port, db=dbname, user=user, password=pwd
        )
        self.db_cur = self.db_conn.cursor()

    def process_item(self, item, spider):
        # 三个值与SQL的三个%s占位符一一对应
        values = (item["name"], item["author"], item["content"])
        sql = "INSERT INTO tangshi(name,author,content) VALUES(%s,%s,%s)"
        self.db_cur.execute(sql, values)
        self.db_conn.commit()
        return item

    def close_spider(self, spider):
        self.db_cur.close()
        self.db_conn.close()
