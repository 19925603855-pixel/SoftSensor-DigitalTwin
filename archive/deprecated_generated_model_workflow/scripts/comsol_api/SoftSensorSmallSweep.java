import com.comsol.model.*;
import com.comsol.model.util.*;

import java.util.Locale;

/**
 * Corrected 8-case COMSOL Java API small sweep for the soft dielectric layer.
 *
 * This is an automation and model-building demo only. It is not a validated
 * scientific model and it does not read the full Step 1 design-space table.
 */
public class SoftSensorSmallSweep {

  private static final String PROJECT_ROOT =
      "C:/Users/19031/Documents/SoftSensor-DigitalTwin";

  private static String currentDesignId = "";
  private static double currentEKPa = 0.0;
  private static double currentThicknessUm = 0.0;
  private static double currentPressureKPa = 0.0;
  private static double currentPoissonRatio = 0.0;
  private static double currentDielectricConstant = 0.0;

  public static Model run() throws Exception {
    String[] designIds = new String[] {
        "D2D_001", "D2D_002", "D2D_003", "D2D_004",
        "D2D_005", "D2D_006", "D2D_007", "D2D_008"};
    double[] eKPaValues = new double[] {100.0, 100.0, 500.0, 500.0, 100.0, 100.0, 100.0, 100.0};
    double[] thicknessValues = new double[] {300.0, 300.0, 300.0, 300.0, 100.0, 500.0, 300.0, 300.0};
    double[] pressureValues = new double[] {10.0, 50.0, 10.0, 50.0, 10.0, 10.0, 10.0, 10.0};
    double[] poissonValues = new double[] {0.45, 0.45, 0.45, 0.45, 0.45, 0.45, 0.48, 0.45};
    double[] dielectricValues = new double[] {2.5, 2.5, 2.5, 2.5, 2.5, 2.5, 2.5, 4.0};

    Model representativeModel = null;

    System.out.println("Running Step 2D corrected COMSOL Java API small sweep.");
    System.out.println("Exactly 8 fixed demo cases are attempted; no full design-space sweep is used.");

    for (int i = 0; i < designIds.length; i++) {
      currentDesignId = designIds[i];
      currentEKPa = eKPaValues[i];
      currentThicknessUm = thicknessValues[i];
      currentPressureKPa = pressureValues[i];
      currentPoissonRatio = poissonValues[i];
      currentDielectricConstant = dielectricValues[i];
      Model model = null;
      boolean keepAsRepresentative = false;
      try {
        model = buildAndSolveCase(i + 1);
        double maxDisplacementUm = evaluateMaximum(
            model, "eval_disp", "sqrt(u^2+v^2)", "um");
        String warning = "";
        double avgCompressionUm;
        try {
          avgCompressionUm = evaluateTopBoundaryAverage(
              model, "eval_comp", "-v", "um");
        } catch (Exception avgError) {
          avgCompressionUm = evaluateMaximum(
              model, "eval_comp_fallback", "-v", "um");
          warning = sanitizeMessage(
              "avg_compression used max vertical compression fallback: "
              + avgError.getMessage());
        }
        double maxStressKPa = evaluateMaximum(
            model, "eval_stress", "solid.mises", "kPa");

        String maxStrain = "NaN";
        try {
          double strainValue = evaluateMaximum(model, "eval_strain", "solid.eeqv", "1");
          maxStrain = formatNumber(strainValue);
        } catch (Exception strainError) {
          warning = appendWarning(
              warning,
              "max_strain not evaluated: " + strainError.getMessage());
        }

        printResult(
            currentDesignId,
            currentEKPa,
            currentThicknessUm,
            currentPressureKPa,
            currentPoissonRatio,
            currentDielectricConstant,
            formatNumber(maxDisplacementUm),
            formatNumber(avgCompressionUm),
            formatNumber(maxStressKPa),
            maxStrain,
            "success",
            warning);

        if (representativeModel == null) {
          representativeModel = model;
          keepAsRepresentative = true;
          representativeModel.label("generated_small_sweep_representative.mph");
          representativeModel.modelPath(PROJECT_ROOT);
          System.out.println("Representative model selected from " + currentDesignId + ".");
        }
      } catch (Exception error) {
        printResult(
            currentDesignId,
            currentEKPa,
            currentThicknessUm,
            currentPressureKPa,
            currentPoissonRatio,
            currentDielectricConstant,
            "NaN",
            "NaN",
            "NaN",
            "NaN",
            "failed",
            sanitizeMessage(error.getMessage()));
      } finally {
        if (model != null && !keepAsRepresentative) {
          try {
            ModelUtil.remove(model.tag());
          } catch (Exception removeError) {
            System.out.println(
                "Warning: could not remove temporary model for "
                + currentDesignId
                + ": "
                + sanitizeMessage(removeError.getMessage()));
          }
        }
      }
    }

    if (representativeModel == null) {
      throw new RuntimeException("All Step 2D small-sweep cases failed.");
    }
    return representativeModel;
  }

  private static Model buildAndSolveCase(int caseNumber) {
    String tag = "step2d_case_" + caseNumber;
    Model model = ModelUtil.create(tag);
    model.label(currentDesignId + "_small_sweep_demo.mph");
    model.modelPath(PROJECT_ROOT);

    model.param().set("width", "5[mm]", "Dielectric layer width");
    model.param().set("E_kPa", formatNumber(currentEKPa) + "[kPa]", "Young's modulus");
    model.param().set(
        "thickness_um",
        formatNumber(currentThicknessUm) + "[um]",
        "Initial dielectric thickness");
    model.param().set(
        "pressure_kPa",
        formatNumber(currentPressureKPa) + "[kPa]",
        "Applied downward top pressure");
    model.param().set(
        "poisson_ratio",
        formatNumber(currentPoissonRatio),
        "Poisson's ratio");
    model.param().set(
        "dielectric_constant",
        formatNumber(currentDielectricConstant),
        "Relative dielectric constant metadata");

    model.component().create("comp1", true);
    model.component("comp1").geom().create("geom1", 2);
    model.component("comp1").geom("geom1").lengthUnit("mm");
    model.component("comp1").geom("geom1").create("r1", "Rectangle");
    model.component("comp1").geom("geom1").feature("r1")
        .set("pos", new String[]{"0", "0"});
    model.component("comp1").geom("geom1").feature("r1")
        .set("size", new String[]{"width", "thickness_um"});
    model.component("comp1").geom("geom1").run();

    model.component("comp1").material().create("mat1", "Common");
    model.component("comp1").material("mat1").label("Soft dielectric - linear elastic demo");
    model.component("comp1").material("mat1").selection().all();
    model.component("comp1").material("mat1").propertyGroup("def")
        .set("youngsmodulus", "E_kPa");
    model.component("comp1").material("mat1").propertyGroup("def")
        .set("poissonsratio", "poisson_ratio");
    model.component("comp1").material("mat1").propertyGroup("def")
        .set("density", "1000[kg/m^3]");

    model.component("comp1").physics().create("solid", "SolidMechanics", "geom1");
    model.component("comp1").physics("solid")
        .label("Solid Mechanics - 2D plane strain intended");

    /*
     * Boundary mapping for this rectangle with lower-left corner at (0, 0):
     *   Boundary 2: bottom long edge, y = 0 -> fixed constraint.
     *   Boundary 4: top long edge, y = thickness_um -> downward pressure load.
     *   Boundaries 1 and 3: left/right side edges -> intentionally left free.
     *
     * Step 2C manual inspection found that the earlier pressure assignment had
     * been applied to a side boundary. Step 2D fixes that by using the verified
     * top long-edge boundary ID, 4, and documenting the full mapping here.
     */
    model.component("comp1").physics("solid").create("fix1", "Fixed", 1);
    model.component("comp1").physics("solid").feature("fix1").selection().set(2);
    model.component("comp1").physics("solid").create("load1", "BoundaryLoad", 1);
    model.component("comp1").physics("solid").feature("load1").selection().set(4);
    model.component("comp1").physics("solid").feature("load1")
        .set("FperArea", new String[]{"0", "-pressure_kPa", "0"});

    model.component("comp1").mesh().create("mesh1");
    model.component("comp1").mesh("mesh1").autoMeshSize(4);
    model.component("comp1").mesh("mesh1").run();

    model.study().create("std1");
    model.study("std1").create("stat", "Stationary");
    model.study("std1").feature("stat").activate("solid", true);

    System.out.println("Solving " + currentDesignId + " with corrected top/bottom boundary mapping.");
    model.study("std1").run();
    return model;
  }

  private static double evaluateMaximum(
      Model model, String tag, String expression, String unit) {
    model.result().numerical().create(tag, "MaxSurface");
    model.result().numerical(tag).selection().all();
    model.result().numerical(tag).set("expr", new String[]{expression});
    model.result().numerical(tag).set("unit", new String[]{unit});
    double[][] values = model.result().numerical(tag).getReal();
    return values[0][0];
  }

  private static double evaluateTopBoundaryAverage(
      Model model, String tag, String expression, String unit) {
    model.result().numerical().create(tag, "AvLine");
    model.result().numerical(tag).selection().geom("geom1", 1);
    model.result().numerical(tag).selection().set(4);
    model.result().numerical(tag).set("expr", new String[]{expression});
    model.result().numerical(tag).set("unit", new String[]{unit});
    double[][] values = model.result().numerical(tag).getReal();
    return values[0][0];
  }

  private static void printResult(
      String designId,
      double eKPa,
      double thicknessUm,
      double pressureKPa,
      double poissonRatio,
      double dielectricConstant,
      String maxDisplacementUm,
      String avgCompressionUm,
      String maxStressKPa,
      String maxStrain,
      String status,
      String warningMessage) {
    System.out.println(
        "STEP2D_RESULT,"
        + designId + ","
        + formatNumber(eKPa) + ","
        + formatNumber(thicknessUm) + ","
        + formatNumber(pressureKPa) + ","
        + formatNumber(poissonRatio) + ","
        + formatNumber(dielectricConstant) + ","
        + maxDisplacementUm + ","
        + avgCompressionUm + ","
        + maxStressKPa + ","
        + maxStrain + ","
        + status + ","
        + sanitizeMessage(warningMessage));
  }

  private static String formatNumber(double value) {
    return String.format(Locale.US, "%.12g", value);
  }

  private static String sanitizeMessage(String message) {
    if (message == null || message.length() == 0) {
      return "";
    }
    return message.replace(',', ';').replace('\n', ' ').replace('\r', ' ');
  }

  private static String appendWarning(String existing, String next) {
    String cleanNext = sanitizeMessage(next);
    if (existing == null || existing.length() == 0) {
      return cleanNext;
    }
    if (cleanNext.length() == 0) {
      return existing;
    }
    return existing + "; " + cleanNext;
  }

  public static void main(String[] args) {
    try {
      ModelUtil.initStandalone(true);
      run();
      System.out.println("Step 2D corrected small sweep completed.");
    } catch (Exception error) {
      System.err.println("Step 2D corrected small sweep failed.");
      error.printStackTrace();
      throw new RuntimeException(error);
    }
  }
}
