import argparse
from pathlib import Path

from eval.dataset import load_dataset
from eval.runner import load_configs, run_evaluation


def main():
    parser = argparse.ArgumentParser(description="Прогнать LLM-классификатор по датасету и сравнить конфигурации.")
    parser.add_argument("--dataset", default="datasets/sample_classification.jsonl", help="Путь к датасету (JSONL)")
    parser.add_argument("--config", default="eval_config.json", help="Путь к конфигу с прогонами (JSON)")
    parser.add_argument("--output-dir", default="results", help="Куда сохранить результаты")
    args = parser.parse_args()

    examples = load_dataset(args.dataset)
    configs = load_configs(args.config)

    print(f"Датасет: {len(examples)} примеров. Конфигураций для сравнения: {len(configs)}.\n")

    summary_df, details_df = run_evaluation(examples, configs)

    output_dir = Path(args.output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)
    summary_df.to_csv(output_dir / "summary.csv", index=False)
    details_df.to_csv(output_dir / "details.csv", index=False)

    print("=== Сводная таблица ===")
    print(summary_df.to_string(index=False))
    print(f"\nПодробные результаты сохранены в {output_dir}/")


if __name__ == "__main__":
    main()
