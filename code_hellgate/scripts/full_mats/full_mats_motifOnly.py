import supereeg as se
from supereeg.helpers import _get_fmri_corr_matrix
import numpy as np
import sys
import os
import time
from config import config
from bandbrain import BandBrain
import json
import ast
from pathlib import Path

fname_var = sys.argv[1]
kernal = sys.argv[2]
params = sys.argv[3]

# Remove curly braces and split by comma
content = params.strip('{}')
pairs = content.split(',')

kernal_parms = {}
for pair in pairs:
    key, value = pair.split(':')
    # Clean up any whitespace
    key = key.strip()
    value = value.strip()
    
    # Try to convert to int/float if possible
    try:
        value = float(value)
    except ValueError:
        # Keep as string if not a number
        pass
    
    kernal_parms[key] = value

print(kernal_parms)  # Output: {'rbf_width': 1, 'kernel': 'rbf', 'C': 10}



fname = fname_var
results_dir = config['resultsdir']
freq = fname.split('_')[-1].split('.bo')[0]
fname = os.path.basename(os.path.splitext(fname)[0])

if os.path.exists(os.path.join(results_dir, fname)):
    print('file already exists')
    exit()


try:
    locs_file = os.path.join(config['locsdir'], freq + '_locs.npz')
    R = np.load(locs_file)['locs']
except:
    locs_file = os.path.join(config['locsdir'], 'raw_locs.npz')
    R = np.load(locs_file)['locs']

    
base_dir = "/mnt/beegfs/projects/brAIn_lab/datasets/eeg/Berezutskaya_data"
sub = fname_var.split("/")[-1].split("_")[0]
task = fname_var.split("/")[-1].split("_")[1] + "_" + fname_var.split("/")[-1].split("_")[2]
file_dir = base_dir+"/"+ sub + f'/ses-mri3t/func/{sub}_ses-mri3t_{task}_bold.nii.gz'
if sub == "sub-09" and task == "task-film_run-2":
    file_dir = base_dir+"/"+ sub + f'/ses-mri3t/func/{sub}_ses-mri3t_task-film_run-1_bold.nii.gz'  
if Path(file_dir).is_file():
    correlation_matrix = _get_fmri_corr_matrix(R,file_dir)
    den = np.ones((len(correlation_matrix),len(correlation_matrix)))
    if kernal == "stationary":
        mo = se.Model(data=None,locs=R,numerator=correlation_matrix,denominator=den,kernal=kernal,rbf_width=float(kernal_parms["rbf_width"]))
    elif kernal == "density":
        mo = se.Model(data=None, locs=R,numerator=correlation_matrix,denominator=den,kernal=kernal,density_parms=kernal_parms)


# save model
mo.save(os.path.join(results_dir, fname))

