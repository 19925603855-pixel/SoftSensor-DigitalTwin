import com.comsol.model.*;
import com.comsol.model.util.*;

import java.util.ArrayList;
import java.util.List;
import java.util.Locale;

/**
 * Step 2F verified-base-model 48-case COMSOL sweep.
 *
 * This script loads the manually verified COMSOL model, updates parameters,
 * solves, and prints machine-readable result rows. It does not build or alter
 * geometry, physics, materials, loads, or boundary conditions from Java.
 */
public class RunVerifiedBaseSweep48 {

  private static final String PROJECT_ROOT =
      "C:/Users/19031/Documents/SoftSensor-DigitalTwin";
  private static final String BASE_MODEL_PATH =
      PROJECT_ROOT + "/comsol/base_model_verified.mph";
  private static final String RUNTIME_MODEL_PATH =
      PROJECT_ROOT + "/outputs/comsol_runtime/data/user/base_model_verified.mph";
  private static final String[] REQUIRED_PARAMETERS = new String[] {
      "E_kPa", "thickness_um", "pressure_kPa",
      "poisson_ratio", "dielectric_constant"};

  public static Model run() throws Exception {
    String[] designIds = buildDesignIds();
    double[] eKPaValues = buildEValues();
    double[] thicknessValues = buildThicknessValues();
    double[] pressureValues = buildPressureValues();
    double[] poissonValues = buildConstantValues(0.45);
    double[] dielectricValues = buildConstantValues(2.5);

    System.out.println("Running Step 2F verified-base-model 48-case sweep.");
    System.out.println("Base model path: " + BASE_MODEL_PATH);
    System.out.println("Runtime model path: " + RUNTIME_MODEL_PATH);
    System.out.println("Exactly 48 design-space cases are attempted; no full 192-case sweep is used.");

    Model validationModel = null;
    try {
      validationModel = loadModelWithFallback("step2f_parameter_validation");
      validateRequiredParameters(validationModel);
    } finally {
      if (validationModel != null) {
        ModelUtil.remove(validationModel.tag());
      }
    }

    Model representativeModel = null;
    int successfulCases = 0;

    for (int i = 0; i < designIds.length; i++) {
      Model model = null;
      boolean keepAsRepresentative = false;
      try {
        model = loadVerifiedBaseModel(i + 1);
        printExpectedParameterStatus(model, designIds[i], "before_update");
        applyParameters(
            model,
            eKPaValues[i],
            thicknessValues[i],
            pressureValues[i],
            poissonValues[i],
            dielectricValues[i]);
        printExpectedParameterStatus(model, designIds[i], "after_update");
        solveModel(model, designIds[i]);

        String warning = "";
        double maxDisplacementUm = evaluateMaximum(model, "maxdisp_" + i, "sqrt(u^2+v^2)", "um");
        double avgCompressionUm;
        try {
          avgCompressionUm = evaluateAverageTopCompression(model, "avgcomp_" + i);
        } catch (Exception avgError) {
          avgCompressionUm = evaluateMaximum(model, "avgcompfallback_" + i, "-v", "um");
          warning = appendWarning(
              warning,
              "avg_compression fallback used max vertical compression: " + avgError.getMessage());
        }

        double maxStressKPa = evaluateMaximum(model, "maxstress_" + i, "solid.mises", "kPa");
        String maxStrain = "NaN";
        try {
          maxStrain = formatNumber(evaluateMaximum(model, "maxstrain_" + i, "solid.eeqv", "1"));
        } catch (Exception strainError) {
          warning = appendWarning(
              warning,
              "max_strain not evaluated: " + strainError.getMessage());
        }

        printResult(
            designIds[i],
            eKPaValues[i],
            thicknessValues[i],
            pressureValues[i],
            poissonValues[i],
            dielectricValues[i],
            formatNumber(maxDisplacementUm),
            formatNumber(avgCompressionUm),
            formatNumber(maxStressKPa),
            maxStrain,
            "success",
            warning);

        successfulCases++;
        if (representativeModel == null) {
          representativeModel = model;
          representativeModel.label("verified_base_sweep48_representative_output.mph");
          representativeModel.modelPath(PROJECT_ROOT);
          keepAsRepresentative = true;
          System.out.println("Representative verified-base sweep model selected from " + designIds[i] + ".");
        }
      } catch (Exception error) {
        printResult(
            designIds[i],
            eKPaValues[i],
            thicknessValues[i],
            pressureValues[i],
            poissonValues[i],
            dielectricValues[i],
            "NaN",
            "NaN",
            "NaN",
            "NaN",
            "failed",
            formatError(error));
      } finally {
        if (model != null && !keepAsRepresentative) {
          try {
            ModelUtil.remove(model.tag());
          } catch (Exception removeError) {
            System.out.println(
                "Warning: could not remove temporary model for "
                + designIds[i]
                + ": "
                + sanitizeMessage(removeError.getMessage()));
          }
        }
      }
    }

    if (successfulCases == 0 || representativeModel == null) {
      throw new RuntimeException("All Step 2F verified-base sweep cases failed.");
    }
    return representativeModel;
  }

  private static String[] buildDesignIds() {
    String[] designIds = new String[48];
    for (int i = 0; i < designIds.length; i++) {
      designIds[i] = String.format(Locale.US, "V48_%03d", i + 1);
    }
    return designIds;
  }

  private static double[] buildEValues() {
    double[] eValues = new double[] {50.0, 100.0, 500.0, 1000.0};
    double[] values = new double[48];
    int index = 0;
    for (double eKPa : eValues) {
      for (int thicknessIndex = 0; thicknessIndex < 3; thicknessIndex++) {
        for (int pressureIndex = 0; pressureIndex < 4; pressureIndex++) {
          values[index] = eKPa;
          index++;
        }
      }
    }
    return values;
  }

  private static double[] buildThicknessValues() {
    double[] thicknessOptions = new double[] {100.0, 300.0, 500.0};
    double[] values = new double[48];
    int index = 0;
    for (int eIndex = 0; eIndex < 4; eIndex++) {
      for (double thicknessUm : thicknessOptions) {
        for (int pressureIndex = 0; pressureIndex < 4; pressureIndex++) {
          values[index] = thicknessUm;
          index++;
        }
      }
    }
    return values;
  }

  private static double[] buildPressureValues() {
    double[] pressureOptions = new double[] {1.0, 10.0, 50.0, 100.0};
    double[] values = new double[48];
    int index = 0;
    for (int eIndex = 0; eIndex < 4; eIndex++) {
      for (int thicknessIndex = 0; thicknessIndex < 3; thicknessIndex++) {
        for (double pressureKPa : pressureOptions) {
          values[index] = pressureKPa;
          index++;
        }
      }
    }
    return values;
  }

  private static double[] buildConstantValues(double value) {
    double[] values = new double[48];
    for (int i = 0; i < values.length; i++) {
      values[i] = value;
    }
    return values;
  }

  private static Model loadVerifiedBaseModel(int caseNumber) throws Exception {
    String tag = "step2f_verified_case_" + caseNumber;
    Model model = loadModelWithFallback(tag);
    model.modelPath(PROJECT_ROOT);
    return model;
  }

  private static Model loadModelWithFallback(String tag) throws Exception {
    try {
      return ModelUtil.load(tag, BASE_MODEL_PATH);
    } catch (Exception primaryError) {
      System.out.println(
          "Warning: canonical base-model load failed; trying runtime copy. "
          + sanitizeMessage(primaryError.getMessage()));
      return ModelUtil.load(tag, RUNTIME_MODEL_PATH);
    }
  }

  private static void validateRequiredParameters(Model model) {
    List<String> missing = new ArrayList<String>();
    for (String name : REQUIRED_PARAMETERS) {
      try {
        model.param().get(name);
      } catch (Exception error) {
        missing.add(name);
      }
    }
    if (!missing.isEmpty()) {
      throw new RuntimeException(
          "Verified base model is missing expected parameter(s): " + String.join("; ", missing));
    }
  }

  private static void applyParameters(
      Model model,
      double eKPa,
      double thicknessUm,
      double pressureKPa,
      double poissonRatio,
      double dielectricConstant) {
    model.param().set("E_kPa", formatNumber(eKPa) + "[kPa]");
    model.param().set("thickness_um", formatNumber(thicknessUm) + "[um]");
    model.param().set("pressure_kPa", formatNumber(pressureKPa) + "[kPa]");
    model.param().set("poisson_ratio", formatNumber(poissonRatio));
    model.param().set("dielectric_constant", formatNumber(dielectricConstant));
  }

  private static void printExpectedParameterStatus(Model model, String designId, String phase) {
    for (String name : REQUIRED_PARAMETERS) {
      try {
        System.out.println(
            "STEP2G_PARAMETER,"
            + designId + ","
            + phase + ","
            + name + ","
            + sanitizeMessage(model.param().get(name)));
      } catch (Exception error) {
        System.out.println(
            "STEP2G_PARAMETER,"
            + designId + ","
            + phase + ","
            + name + ",missing:"
            + sanitizeMessage(error.getMessage()));
      }
    }
  }

  private static void solveModel(Model model, String designId) {
    String[] studies = model.study().tags();
    if (studies.length == 0) {
      throw new RuntimeException("No study found in verified base model.");
    }
    System.out.println("Solving " + designId + " from verified base model using study " + studies[0] + ".");
    model.study(studies[0]).run();
  }

  private static double evaluateMaximum(
      Model model, String tag, String expression, String unit) {
    model.result().numerical().create(tag, "MaxSurface");
    model.result().numerical(tag).selection().all();
    model.result().numerical(tag).set("expr", new String[] {expression});
    model.result().numerical(tag).set("unit", new String[] {unit});
    double[][] values = model.result().numerical(tag).getReal();
    return values[0][0];
  }

  private static double evaluateAverageTopCompression(Model model, String tag) {
    String geometryTag = firstGeometryTag(model);
    model.result().numerical().create(tag, "AvLine");
    model.result().numerical(tag).selection().geom(geometryTag, 1);
    model.result().numerical(tag).selection().set(4);
    model.result().numerical(tag).set("expr", new String[] {"-v"});
    model.result().numerical(tag).set("unit", new String[] {"um"});
    double[][] values = model.result().numerical(tag).getReal();
    return values[0][0];
  }

  private static String firstGeometryTag(Model model) {
    String[] componentTags = model.component().tags();
    if (componentTags.length == 0) {
      throw new RuntimeException("No component found in verified base model.");
    }
    String[] geometryTags = model.component(componentTags[0]).geom().tags();
    if (geometryTags.length == 0) {
      throw new RuntimeException("No geometry found in verified base model component " + componentTags[0] + ".");
    }
    return geometryTags[0];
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
        "STEP2F_RESULT,"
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

  private static String formatError(Throwable error) {
    if (error == null) {
      return "";
    }
    StringBuilder builder = new StringBuilder();
    Throwable current = error;
    int depth = 0;
    while (current != null && depth < 4) {
      if (builder.length() > 0) {
        builder.append(" | caused by: ");
      }
      builder.append(current.getClass().getName());
      if (current.getMessage() != null && current.getMessage().length() > 0) {
        builder.append(": ").append(current.getMessage());
      }
      current = current.getCause();
      depth++;
    }
    return sanitizeMessage(builder.toString());
  }

  public static void main(String[] args) {
    try {
      ModelUtil.initStandalone(true);
      run();
      System.out.println("Step 2F verified-base-model 48-case sweep completed.");
    } catch (Exception error) {
      System.err.println("Step 2F verified-base-model 48-case sweep failed.");
      error.printStackTrace();
      throw new RuntimeException(error);
    }
  }
}
