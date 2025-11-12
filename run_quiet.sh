#!/bin/bash
# Run HydraCompress in quiet mode (no debug output)

export HYDRA_DEBUG=false
python "$@"