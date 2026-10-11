
import pymysql
import asyncio
import time
import sys

async def connect():
        try:
                base = pymysql.connect(
                        host='193.23.199.80',
                        port=3306,
                        user='u52_62cbWmNNDp',
                        password='hCdGA0G0HCgB1TxrP1J.xCY3',
                        database='s52_iflame',
                        cursorclass=pymysql.cursors.DictCursor
                )
                cur = base.cursor()
                return base, cur
        except pymysql.OperationalError:
                print(f"operation error {sys.exc_info()[1]} at {time.ctime(time.time())}")