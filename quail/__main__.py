import fire

from . import 鹌鹑


def main():
    fire.Fire({
        '注册': 鹌鹑.注册,
        '恢复': 鹌鹑.恢复,
        '加组': 鹌鹑.加组,
        '监控上网': 鹌鹑.监控上网,
    })


if __name__ == '__main__':
    main()
