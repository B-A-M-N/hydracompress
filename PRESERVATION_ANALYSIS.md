# Preservation Ratio Analysis & Fix

## Current Status: 9.5% Preserved (Should be 20-30%)

### Root Cause Analysis

1. **Budget Calculation Issue**
   - With 50 files, per-file budget becomes tiny
   - Critical files: 4,169 chars each
   - Original file: ~4,000 chars each
   - So we're preserving ~100% but it's still only 9.5% total

2. **The Real Problem**
   - We're including too many files (50 files)
   - Each file gets tiny budget
   - Total is still under 10%

3. **The Math**
   ```
   50 files × 4,000 chars = 200,000 chars original
   20 files × 4,169 chars = 83,380 chars (critical, full)
   20 files × 2,501 chars = 50,020 chars (supporting, compressed)
   10 files × 833 chars = 8,330 chars (reference, heavily compressed)
   Total: 141,730 chars budgeted
   Actual: 19,031 chars (only 9.5%)
   ```

### Why Only 9.5%?

The compression methods are TRUNCATING to fit max_size:
- moderate_compress truncates at max_size
- heavy_compress truncates at max_size
- meta_sampling was truncating at max_size (fixed)

### The Solution

We need to:
1. **Preserve minimum 20% ALWAYS**
2. **Calculate backwards from target preservation**
3. **Never truncate below minimum**

### Implementation Fix Needed

```python
def calculate_file_budget(original_size, target_preservation=0.20):
    """
    Calculate budget to ensure minimum preservation
    """
    # NEVER compress more than 5x for generation
    max_compression = 5.0
    
    # Calculate minimum size to preserve
    min_size = int(original_size * target_preservation)
    
    # This is the budget for this file
    return min_size
```

### Files to Fix

1. **optimized_compression_engine.py**
   - Fix budget calculation to ensure 20% minimum

2. **generation_optimized_compression.py**
   - Fix compression methods to respect preservation
   - Never truncate below minimum

3. **meta_sampling_engine.py**
   - Already fixed to preserve minimum ratio

### Expected Results After Fix

```
Original: 200,000 chars
Target: 20% = 40,000 chars minimum
Actual after fix: ~40,000-50,000 chars
Compression: 4-5x (not 10x)
```

## Current Fixes Applied

✅ Meta-sampling enforces minimum preservation
✅ Target ratios adjusted (30% for generation)
⚠️ Budget calculation still needs fixing
⚠️ Compression methods still truncating

## Next Steps

1. Fix budget calculation in optimized_compression_engine.py
2. Ensure compression methods respect minimum preservation
3. Test with 50+ files to verify 20% minimum