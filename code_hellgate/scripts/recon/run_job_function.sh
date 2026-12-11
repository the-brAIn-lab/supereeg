#!/bin/bash -l

# DO NOT MODIFY THIS FILE!
# MODIFY config.py AND create_and_submit_jobs.py AS NEEDED

#SBATCH --job-name=recon

#SBATCH --output=/mnt/beegfs/projects/jc158347/supereeg_jcs/scripts/recon/recon_log.txt
#SBATCH --error=/mnt/beegfs/projects/jc158347/supereeg_jcs/scripts/recon/recon_error.txt

#SBATCH --open-mode=append

#SBATCH --nodes=1

#SBATCH --cpus-per-task=10

#SBATCH --mem-per-cpu=30gb

#SBATCH --mail-user=jose.carmona-sanchez@umconnect.umt.edu

# set the working directory *of this script* to the directory from which the job was submitted

source /opt/conda/etc/profile.d/conda.sh

conda activate supereeg_env

# run the job
python /mnt/beegfs/projects/jc158347/supereeg_jcs/scripts/recon/recon_job_submit_function.py stationary '''{'rbf_width': 5}''' False
