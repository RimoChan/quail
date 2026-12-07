import fire

from . import 鹌鹑


def main():
    fire.Fire({
        '注册': 鹌鹑.注册,
        '恢复': 鹌鹑.恢复,
        '加组': 鹌鹑.加组,
        '监控': 鹌鹑.监控,
    })


if __name__ == '__main__':
    main()
