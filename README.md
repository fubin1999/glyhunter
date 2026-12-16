# GlyHunter

*version: 0.1.8*

## Installation

Navigate to the glyhunter directory (the directory containing pyproject.toml).

```shell
cd path/to/glyhunter
```

Install via pipx (please install [pipx](https://github.com/pypa/pipx) first).

```shell
pipx install .
```

If you have previously installed GlyHunter and need to overwrite with a new version, use the `--force` option.

```shell
pipx install . --force
```

### Optional web interface

The CLI supports Python 3.10 and newer. The optional Streamlit interface requires Python 3.11 or newer and is installed separately. From a source checkout with Poetry:

```shell
poetry install --with streamlit
poetry run streamlit run streamlit/gui.py
```

## First Time Use

Please initialize GlyHunter on first use.

```shell
glyhunter init
```

This command creates a `.glyhunter` folder in your user directory, containing the configuration file `config.yaml` and the default glycan database.

Re-initialization is generally not required after reinstallation. If you want to re-initialize, use the `glyhunter init --force` command.

## Usage

### Overview

Usage: glyhunter COMMAND [ARGS, OPTIONS]...

Commands:

- `config`: View and update GlyHunter configuration.
- `db`: View and update GlyHunter database.
- `init`: Initialize GlyHunter.
- `run`: Run the GlyHunter workflow.

Options:

- `config`:
  - `--copy`: Copy the configuration file to a directory.
  - `--update`: Update the configuration file.
  - `-h`, `--help`: Show help.
- `db`:
  - `--copy`: Copy the database file to a directory.
  - `--update`: Update the database file.
  - `-h`, `--help`: Show help.
- `init`:
  - `-f`, `--force`: Force re-initialization.
  - `-h`, `--help`: Show help.
- `run`:
  - `-c`, `--config`: Specify the configuration file.
  - `-d`, `--database`: Specify the database file.
  - `-n`, `--denovo`: Run in De-Novo mode.
  - `-o`, `--output`: Specify the output directory.
  - `-a`, `--all-candidates`: Output all candidates.
  - `-h`, `--help`: Show help.

### Running GlyHunter

GlyHunter can directly process mass list files exported from flexAnalysis (XLSX files).

```shell
glyhunter run data.xlsx
```

Here, `data.xlsx` is the mass list file exported from flexAnalysis.
GlyHunter will create a folder named after the XLSX filename (without extension) plus "_glyhunter_results".
For example, in the above case, GlyHunter will create a folder named `data_glyhunter_results`.

The folder contains:

- Results for each spectrum (different sheets in the original XLSX file) are saved to individual CSV files, named after the original sheet names.
- Three summary tables consolidating intensity, area, and sn values.

### Modifying the Global Configuration File

GlyHunter's configuration file is a YAML file named `config.yaml`, located by default in the `.glyhunter` folder in your user directory.
To modify the configuration file, first copy it to a directory using `glyhunter config --copy`, then edit it.

For example:

```shell
glyhunter config --copy /Users/username/Desktop
```

This will create a copy of the configuration file named `config.yaml` in `/Users/username/Desktop`.
Please modify and save this file; detailed instructions are included within the file itself.
After modification, run the `glyhunter config --update` command to update GlyHunter's configuration.

```shell
glyhunter config --update /Users/username/Desktop/config.yaml
```

### Modifying the Global Glycan Database

GlyHunter's glycan database is a BYONIC file located in the `.glyhunter` folder in your user directory.
The default database is the human serum N-glycan database. To modify it, use `glyhunter db --update` to update the database file.
Similarly, you can use the `glyhunter db --copy` command to save a copy of the current database.

The BYONIC file format is: Glycan composition % Glycan mass, for example:

```
Hex(5)HexNAc(2) % 2039.742
```

Note that the mass after `%` is ignored by GlyHunter, as GlyHunter calculates masses itself.

### Specifying Temporary Configuration or Database at Runtime

You can use the `-c` or `-d` options to temporarily specify a configuration file or database at runtime.
For example:

```shell
glyhunter run data.xlsx -c /Users/username/Desktop/config.yaml -d /Users/username/Desktop/db.byonic
```

Configuration files or databases specified this way only take effect for the current run and do not affect the global configuration.

### Specifying the Output Folder

By default, GlyHunter outputs to a folder named after the input XLSX filename plus "_glyhunter_results".
To change the output folder name, use the `-o` or `--output` option.

For example:

```shell
glyhunter run data.xlsx -o results
```

### Outputting All Candidate Results

By default, GlyHunter outputs the best-matching glycan composition result for each peak. If multiple glycan compositions fall within the tolerance (tol) of a peak,
the one with the smallest ppm value is selected as the best match. To output all candidate results, use the `-a` or `--all-candidates` option.

In "all candidates" mode, in each spectrum's results, **a single peak may have multiple glycan composition results, meaning one peak's search results may span multiple rows**.
For example, for a peak with a molecular weight of 1663.265, there may be the following two results:

|         glycan         |  raw_mz  | calibrated_mz | theoretical_mz | ... |
|:----------------------:|:--------:|:-------------:|:--------------:|:---:|
|    Hex(5)HexNAc(4)     | 1663.265 |   1663.580    |    1663.582    | ... |
| Hex(3)HexNAc(2)dHex(5) | 1663.265 |   1663.580    |    1663.607    | ... |

You can use `raw_mz` or `calibrated_mz` as the identifier for each peak. Additionally, in this mode, GlyHunter
will not generate summary tables, as the content of a specific glycan in a specific sample cannot be determined.

### De-Novo Mode

By default, GlyHunter uses database search mode, i.e., using a glycan database for glycan annotation.
GlyHunter also supports De-Novo mode, which does not use a database but calculates all possible glycan compositions based on molecular weight.
Use the `-n` or `--denovo` option to run in De-Novo mode.

```shell
glyhunter run data.xlsx --denovo
```

When using De-Novo mode, GlyHunter ignores the glycan database, even if one is specified in the configuration file (default or specified with `-c`).
Additionally, the `--denovo` option cannot be used together with the `-d` (`--database`) option.

De-novo mode computation is very time-consuming and may produce many false positive results. To reduce false positives and speed up computation,
please edit the `constraints` parameter in the configuration file to limit the number of each monosaccharide.
