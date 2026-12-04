# Dye Batch Strip Sequence

Compare synthetic swatch sequences and rank neighboring color steps by perceptual difference.

![Terminal capture of the synthetic sample](docs/demo.webp)

## Run

Run the bundled sample and checks from this folder with Python 3.11 or later.

```sh
python app.py sample.json
python check.py
```

Add `--json` to print the full report as JSON.

## Input and interpretation

Enter a named list of measured swatches in the order they appear on each strip. Use three CIELAB coordinates per swatch, with L* from 0 to 100. Provide measurements taken under consistent conditions. The bundled sample is synthetic.

Each step uses ΔE*ab (CIE76), the Euclidean distance between two neighboring CIELAB coordinates. The report ranks adjacent steps by decreasing difference and keeps strip order for ties. An optional numeric limit flags steps whose difference is strictly greater than that value. Choose a limit for your own comparison. The JSON report includes the mean and largest adjacent difference in each strip, or null for a strip with one swatch.

[CIELAB colour difference definition](https://cie.co.at/eilvterm/17-23-077)
