#!/usr/bin/env bash
set -e
python prepare_data.py --infile data/sample_dataset.jsonl --outdir data/hf_dataset
python train_lora_phi2.py --dataset_dir data/hf_dataset --model_name microsoft/phi-2 --output_dir lora_out --epochs 2 --per_device_batch_size 1 --gradient_accumulation_steps 8 --max_length 256 --learning_rate 2e-4