import sys

from vocabulary import (
    add_new_word,
    get_words_for_review,
    update_review,
    list_words_by_type,
    get_statistics,
    get_due_today_count,
    VALID_TYPES,
    VALID_GENDERS,
)


def print_help():
    print("西班牙语单词复习工具")
    print()
    print("用法:")
    print("  python main.py add <西语> <中文> --gender <阴/阳/无> --type <词性>")
    print("  python main.py review")
    print("  python main.py list [--type <词性>]")
    print("  python main.py due-today")
    print("  python main.py stats")
    print()
    print(f"词性: {', '.join(VALID_TYPES)}")
    print(f"性别: {', '.join(VALID_GENDERS)} (动词和副词必须为'无')")
    print()
    print("复习评分: 1=容易(7天后), 2=一般(3天后), 3=困难(明天)")


def parse_add_args(args):
    if len(args) < 6:
        return None, "参数不足"

    spanish = args[2]
    chinese = args[3]
    gender = None
    word_type = None

    i = 4
    while i < len(args):
        if args[i] == "--gender" and i + 1 < len(args):
            gender = args[i + 1]
            i += 2
        elif args[i] == "--type" and i + 1 < len(args):
            word_type = args[i + 1]
            i += 2
        else:
            return None, f"未知参数: {args[i]}"

    if not gender:
        return None, "缺少 --gender 参数"
    if not word_type:
        return None, "缺少 --type 参数"

    if word_type not in VALID_TYPES:
        return None, f"词性必须是: {', '.join(VALID_TYPES)}"
    if gender not in VALID_GENDERS:
        return None, f"性别必须是: {', '.join(VALID_GENDERS)}"

    return (spanish, chinese, gender, word_type), None


def parse_list_args(args):
    word_type = None
    i = 2
    while i < len(args):
        if args[i] == "--type" and i + 1 < len(args):
            word_type = args[i + 1]
            i += 2
        else:
            return None, f"未知参数: {args[i]}"
    return word_type, None


def handle_add(args):
    parsed, err = parse_add_args(args)
    if err:
        print(f"错误: {err}")
        print_help()
        return 1

    spanish, chinese, gender, word_type = parsed
    success, msg = add_new_word(spanish, chinese, gender, word_type)
    print(msg if success else f"错误: {msg}")
    return 0 if success else 1


def handle_review():
    words = get_words_for_review(5)
    if not words:
        print("今天没有需要复习的单词！")
        return 0

    print(f"开始复习，共 {len(words)} 个单词")
    print("-" * 40)

    for i, word in enumerate(words, 1):
        print(f"\n[{i}/{len(words)}] {word['spanish']}")
        if word["gender"] != "无":
            print(f"    词性: {word['type']} ({word['gender']})")
        else:
            print(f"    词性: {word['type']}")

        user_input = input("    请输入中文意思: ").strip()

        print(f"    正确答案: {word['chinese']}")

        while True:
            rating = input("    自评掌握程度 (1=容易, 2=一般, 3=困难): ").strip()
            if rating in ["1", "2", "3"]:
                break
            print("    请输入 1、2 或 3")

        success, msg = update_review(word["spanish"], int(rating))
        print(f"    {msg}")

    print("\n" + "-" * 40)
    print("复习完成！")
    return 0


def handle_list(args):
    word_type, err = parse_list_args(args)
    if err:
        print(f"错误: {err}")
        return 1

    words, err = list_words_by_type(word_type)
    if err:
        print(f"错误: {err}")
        return 1

    if not words:
        if word_type:
            print(f"没有找到词性为'{word_type}'的单词")
        else:
            print("还没有添加任何单词")
        return 0

    if word_type:
        print(f"词性: {word_type} (共 {len(words)} 个)")
    else:
        print(f"所有单词 (共 {len(words)} 个)")
    print("-" * 60)
    print(f"{'西语':<15} {'中文':<12} {'词性':<6} {'性别':<4} {'下次复习':<10}")
    print("-" * 60)

    for w in words:
        gender = w["gender"] if w["gender"] != "无" else "-"
        print(f"{w['spanish']:<15} {w['chinese']:<12} {w['type']:<6} {gender:<4} {w['next_review_date']:<10}")

    return 0


def handle_due_today():
    count = get_due_today_count()
    print(f"今天到期需要复习的单词: {count} 个")
    return 0


def handle_stats():
    stats = get_statistics()
    print("=" * 40)
    print("词汇统计")
    print("=" * 40)
    print(f"总词汇量: {stats['total']} 个")
    print()
    print("词性分布:")
    for word_type, count in stats["by_type"].items():
        if stats["total"] > 0:
            percent = count / stats["total"] * 100
            print(f"  {word_type:<6}: {count:>3} 个 ({percent:>5.1f}%)")
        else:
            print(f"  {word_type:<6}: {count:>3} 个")
    print()
    print(f"今天到期复习: {stats['due_today']} 个")
    print("=" * 40)
    return 0


def main():
    if len(sys.argv) < 2:
        print_help()
        return 1

    command = sys.argv[1]

    if command == "add":
        return handle_add(sys.argv)
    elif command == "review":
        return handle_review()
    elif command == "list":
        return handle_list(sys.argv)
    elif command == "due-today":
        return handle_due_today()
    elif command == "stats":
        return handle_stats()
    elif command in ["-h", "--help", "help"]:
        print_help()
        return 0
    else:
        print(f"未知命令: {command}")
        print_help()
        return 1


if __name__ == "__main__":
    sys.exit(main())
