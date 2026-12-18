"""Per-folder kernel audit patches for drivers/mfd."""

from typing import Callable

from .common import apply_anchor_patch


def apply(kroot: str, patch_file: Callable) -> None:
    """Apply confirmed bug fixes in drivers/mfd."""
    apply_anchor_patch(
        kroot,
        patch_file,
        "drivers/mfd/qcom-i2c-pmic.c",
        "/* COS17_I2C_PMIC_REGMAP_IS_ERR_FIX */",
        "qcom-i2c-pmic.c check IS_ERR on devm_regmap_init_i2c return",
        [
            (
                "\tchip->regmap = devm_regmap_init_i2c(client, &i2c_pmic_regmap_config);\n"
                "\tif (!chip->regmap)\n"
                "\t\treturn -ENODEV;\n",
                "\tchip->regmap = devm_regmap_init_i2c(client, &i2c_pmic_regmap_config);\n"
                "\tif (IS_ERR(chip->regmap)) /* COS17_I2C_PMIC_REGMAP_IS_ERR_FIX */\n"
                "\t\treturn PTR_ERR(chip->regmap);\n",
            ),
        ],
    )
