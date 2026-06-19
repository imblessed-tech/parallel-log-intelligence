# Benchmark Results

Benchmark executed using the production processing pipeline and multiprocessing architecture.

## Hardware Specifications
- **CPU**: Intel Core Processor (GenuineIntel Family 6 Model 140)
- **Logical Cores**: 8 cores
- **OS**: Windows (64-bit)
- **Python**: Python 3.13.7

## Benchmark Configuration
- Chunk Size: 50,000 lines
- Runs Per Configuration: 3

## Performance Metrics
| Workers | Avg Time (s) | Speedup |
|---------|--------------|---------|
| 1 | 7.90 | 1.0x |
| 2 | 4.61 | 1.71x |
| 4 | 3.20 | 2.47x |
| 8 | 3.89 | 2.03x |
