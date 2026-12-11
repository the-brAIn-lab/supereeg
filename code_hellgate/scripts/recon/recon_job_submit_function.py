#!/usr/bin/python

# create a bunch of job scripts
from config import config
from subprocess import call, run, PIPE
import glob
import os
import socket
import getpass
import datetime as dt
import supereeg as se
from supereeg.load import load
import sys
import pandas as pd
from supereeg.helpers import filter_subj as filtsub
import numpy as np
import slurmjobmanager as slurmjobmanager
from main_config import main_config
import yaml
import ast
from recon_function import run_recon

# ====== MODIFY ONLY THE CODE BETWEEN THESE LINES ======
try:
    os.stat(config['resultsdir'])
except:
    os.makedirs(config['resultsdir'])

def electrode_search(fname, threshold=10):
    basefname = os.path.basename(fname)
    freq = fname.split('_')[-1].split('.bo')[0]
    og_fname = os.path.join(config['og_bodir'], basefname.split('_' + freq)[0] + '.bo')
    if not freq in set(['delta', 'theta', 'alpha', 'beta', 'lgamma', 'hgamma', 'broadband', 'raw']):
        og_fname = fname 
    kurt_vals = se.load(og_fname, field='kurtosis')
    thresh_bool = kurt_vals > threshold
    return sum(~thresh_bool)


# each job command should be formatted as a string
job_script = os.path.join(os.path.dirname(os.path.realpath(__file__)), 'recon.py')

freqnames = ['delta', 'theta', 'alpha', 'beta', 'lgamma', 'hgamma', 'broadband']
completed = []
for freq in freqnames:
    completed += glob.glob(os.path.join(config['resultsdir'], freq + '_recon', '*_within.npz'))


completed = set(['_'.join(os.path.basename(os.path.splitext(f)[0]).split('_')[:-2]) for f in completed])

all_files = set(glob.glob(os.path.join(config['datadir'],'*.bo')))

files = all_files - completed

# bos = ('BW001.bo', 'BW013.bo')file_
# files = list(map(lambda x: os.path.join(config['datadir'],x), bos))
#print(files)
files = glob.glob(os.path.join(config['datadir'],'*.bo')) + glob.glob(os.path.join(config['og_bodir'], '*.bo'))

file_nums = [(a, i) for item, (a,b) in enumerate(zip(files, map(lambda e :electrode_search(e), files))) for i in range(b)]

print('num of remaining jobs: ' + str(len(file_nums)))

# options for model: 'pyFR_union', 'example_model', 'gray'
model = str('pyFR_union')

kernal = sys.argv[1]
params = sys.argv[2]
apply_motif = sys.argv[3]

job_commands = list(map(lambda x: x[0]+ " " +str(x[1][0])+ " " +str(x[1][1])+ " " +model + " " +kernal+" "+params+" "+apply_motif, zip([job_script]* len(file_nums), file_nums)))

# job_names should specify the file name of each script (as a list, of the same length as job_commands)
job_names = list(map(lambda x: os.path.splitext(os.path.basename(x[0]))[0]+"_"+str(x[1])+"_" + model+ "_" + kernal + '.sh', file_nums))



# ====== MODIFY ONLY THE CODE BETWEEN THESE LINES ======



script_dir = config['scriptdir']
lock_dir = config['lockdir']
lock_dir_exists = False

# noinspection PyBroadException
try:
    os.stat(config['startdir'])
except:
    os.makedirs(config['startdir'])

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
        if '.' in value:
            value = float(value)
        else:
            value = int(value)
    except ValueError:
        # Keep as string if not a number
        pass
    
    kernal_parms[key] = value

apply_motif = ast.literal_eval(apply_motif)
for n, c in zip(job_names, job_commands):
    bo_name = c.split(" ")[1]
    elect_ind = int(c.split(" ")[2])

    run_recon(bo_name,elect_ind,model,kernal,kernal_parms,apply_motif)

    
