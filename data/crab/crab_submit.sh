#!/usr/bin/env bash
set -e
# Filled by runFactory.py with the release the job ends in (if newer than 13_2_10): CRAB post-processing runs
# edmProvDump on the output in the submit release, which cannot read output of a newer release.
export SCRAM_ARCH=@@SCRAM_ARCH@@
cmsrel @@CMSSW_VERSION@@
cd @@CMSSW_VERSION@@/src
cmsenv
cd ../..
crab submit -c crab.py
