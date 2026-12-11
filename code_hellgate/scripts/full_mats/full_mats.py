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
apply_motif = ast.literal_eval(sys.argv[4])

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


def electrode_search(fname, threshold=10):
    # searching original .bo
    fname = os.path.basename(os.path.splitext(fname)[0])
    fname = os.path.join(config['og_bodir'], fname.split('_' + freq)[0] + '.bo')
    try:
        kurt_vals = se.load(fname, field='kurtosis')
    except:
        kurt_vals = se.load(fname_var, field='kurtosis')
    thresh_bool = kurt_vals > threshold
    return sum(~thresh_bool)

try:
    locs_file = os.path.join(config['locsdir'], freq + '_locs.npz')
    R = np.load(locs_file)['locs']
except:
    locs_file = os.path.join(config['locsdir'], 'raw_locs.npz')
    R = np.load(locs_file)['locs']

elec_count = electrode_search(fname_var)

try:
    if not os.path.exists(results_dir):
        os.makedirs(results_dir)
except OSError as err:
   print(err)


if elec_count > 1: 

    print('creating model object: ' + fname)

    # load brain object
    numtries = 0
    loaded = False
    while numtries < 20 and not loaded:
        try:
            bo = se.load(fname_var)
            loaded = True
        except:
            numtries += 1
            time.sleep(5)
    bo = se.load(fname_var)

    # load original brain object
    og_fname = os.path.join(config['og_bodir'], fname.split('_' + freq)[0] + '.bo')
    try:
        og_bo = se.load(og_fname)
    except:
        og_bo = se.load(fname_var)
    og_bo.update_filter_inds()

    # turn it into fancy ~BandBrain~
    bo = BandBrain(bo, og_bo=og_bo, og_filter_inds=og_bo.filter_inds)

    # filter
    bo.apply_filter()

    # turn it back into a vanilla Brain
    bo = se.Brain(bo)


    if apply_motif:
        base_dir = "/mnt/beegfs/projects/brAIn_lab/datasets/eeg/Berezutskaya_data"
        corr_holder = "/mnt/beegfs/projects/brAIn_lab/datasets/eeg/Berezutskaya_data/fullmats_corr_holder"
        sub = fname_var.split("/")[-1].split("_")[0]
        task = fname_var.split("/")[-1].split("_")[1] + "_" + fname_var.split("/")[-1].split("_")[2]
        matrix_path = [corr_holder+f"/motif_correlation_{task}_{sub}.npy"]
        file_dir = base_dir+"/"+ sub + f'/ses-mri3t/func/{sub}_ses-mri3t_{task}_bold.nii.gz'
        if sub == "sub-09" and task == "task-film_run-2":
            file_dir = base_dir+"/"+ sub + f'/ses-mri3t/func/{sub}_ses-mri3t_task-film_run-1_bold.nii.gz'  
        if Path(file_dir).is_file():
            if kernal == "stationary":
                mo = se.Model(bo, kernal=kernal,rbf_width=float(kernal_parms["rbf_width"]))
            elif kernal == "density":
                mo = se.Model(bo, kernal=kernal,density_parms=kernal_parms)
            correlation_matrix = _get_fmri_corr_matrix(mo.get_locs().to_numpy(),file_dir)
            np.save(matrix_path[0],correlation_matrix)
            if kernal == "stationary":
                mo = se.Model(bo, locs=R, kernal=kernal,rbf_width=float(kernal_parms["rbf_width"]),apply_motif=apply_motif,motif_matrix_paths=matrix_path)
            elif kernal == "density":
                mo = se.Model(bo, locs=R, kernal=kernal,density_parms=kernal_parms,apply_motif=apply_motif,motif_matrix_paths=matrix_path)
        else:
            print(f"{sub}_{task} has no fmri data reverting back to default no motif model")
            if kernal == "stationary":
                mo = se.Model(bo, locs=R, kernal=kernal,rbf_width=float(kernal_parms["rbf_width"]))
            elif kernal == "density":
                mo = se.Model(bo, locs=R, kernal=kernal,density_parms=kernal_parms)
    else:
        if kernal == "stationary":
            mo = se.Model(bo, locs=R, kernal=kernal,rbf_width=float(kernal_parms["rbf_width"]))
        elif kernal == "density":
            mo = se.Model(bo, locs=R, kernal=kernal,density_parms=kernal_parms)

    # save model
    mo.save(os.path.join(results_dir, fname))

else:
    print('skipping model (not enough electrodes pass kurtosis threshold): ' + fname_var)
