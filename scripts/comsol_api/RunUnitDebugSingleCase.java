import com.comsol.model.*;
import com.comsol.model.util.*;

import java.util.Locale;

/**
 * Step 2G unit-preserving single-case gate.
 *
 * This loads the manually verified COMSOL model, updates only expected
 * parameters with explicit units, solves one reference case, and prints
 * parameter values before and after update for unit verification.
 */
public class RunUnitDebugSingleCase {

  private static final String PROJECT_ROOT =
      "C:/Users/19031/Documents/SoftSensor-DigitalTwin";
  private static final String BASE_MODEL_PATH =
      PROJECT_ROOT + "/comsol/base_model_verified.mph";
  private static final String RUNTIME_MODEL_PATH =
      PROJECT_ROOT + "/outputs/comsol_runtime/data/user/base_model_verified.mph";
  private static final String OUTPUT_MODEL_PATH =
      PROJECT_ROOT + "/comsol/unit_debug_verified_base_single_case_output.mph";

  private static final String DESIGN_ID = "UNIT_DEBUG_001";
  private static final double E_KPA = 100.0;
  private static final double THICKNESS_UM = 300.0;
  private static final double PRESSURE_KPA = 10.0;
  private static final double POISSON_RATIO = 0.45;
  private static final double DIELECTRIC_CONSTANT = 2.5;
  private static final String[] REQUIRED_PARAMETERS = new String[] {
      "E_kPa", "thickness_um", "pressure_kPa",
      "poisson_ratio", "dielectric_constant"};

  public static Model run() throws Exception {
    System.out.println("UNIT_DEBUG_CASE_ATTEMPTED," + DESIGN_ID);
    System.out.println("UNIT_DEBUG_BASE_MODEL_PATH," + BASE_MODEL_PATH);
    Model model = loadModelWithFallback();
    model.modelPath(PROJECT_ROOT);

    printExpectedParameterStatus(model, "before_update");
    applyParameters(model);
    printExpectedParameterStatus(model, "after_update");

    rebuildGeometry(model);
    remesh(model);
    clearOldSolutions(model);
    runStationaryStudy(model);

    String warning = "";
    double maxDisplacementUm = evaluateMaximum(model, "unit_dbg_maxdisp", "sqrt(u^2+v^2)", "um");
    double avgCompressionUm;
    try {
      avgCompressionUm = evaluateAverageTopCompression(model, "unit_dbg_avgcomp");
    } catch (Exception avgError) {
      avgCompressionUm = evaluateMaximum(model, "unit_dbg_avgcompfallback", "-v", "um");
      warning = appendWarning(
          warning,
          "avg_compression fallback used max vertical compression: " + avgError.getMessage());
    }
    double maxStressKPa = evaluateMaximum(model, "unit_dbg_maxstress", "solid.mises", "kPa");
    String maxStrain = "NaN";
    try {
      maxStrain = formatNumber(evaluateMaximum(model, "unit_dbg_maxstrain", "solid.eeqv", "1"));
    } catch (Exception strainError) {
      warning = appendWarning(warning, "max_strain not evaluated: " + strainError.getMessage());
    }

    System.out.println(
        "UNIT_DEBUG_RESULT,"
        + DESIGN_ID + ","
        + formatNumber(E_KPA) + ","
        + formatNumber(THICKNESS_UM) + ","
        + formatNumber(PRESSURE_KPA) + ","
        + formatNumber(POISSON_RATIO) + ","
        + formatNumber(DIELECTRIC_CONSTANT) + ","
        + formatNumber(maxDisplacementUm) + ","
        + formatNumber(avgCompressionUm) + ","
        + formatNumber(maxStressKPa) + ","
        + maxStrain + ",success,"
        + sanitizeMessage(warning));

    model.save(OUTPUT_MODEL_PATH);
    System.out.println("UNIT_DEBUG_COMPLETED,success");
    return model;
  }

  private static Model loadModelWithFallback() throws Exception {
    try {
      return ModelUtil.load("step2g_unit_debug", BASE_MODEL_PATH);
    } catch (Exception primaryError) {
      System.out.println(
          "UNIT_DEBUG_LOAD_FALLBACK,canonical_load_failed,"
          + sanitizeMessage(primaryError.getMessage()));
      return ModelUtil.load("step2g_unit_debug", RUNTIME_MODEL_PATH);
    }
  }

  private static void applyParameters(Model model) {
    requireParameter(model, "E_kPa");
    requireParameter(model, "thickness_um");
    requireParameter(model, "pressure_kPa");
    requireParameter(model, "poisson_ratio");
    requireParameter(model, "dielectric_constant");
    model.param().set("E_kPa", formatNumber(E_KPA) + "[kPa]");
    model.param().set("thickness_um", formatNumber(THICKNESS_UM) + "[um]");
    model.param().set("pressure_kPa", formatNumber(PRESSURE_KPA) + "[kPa]");
    model.param().set("poisson_ratio", formatNumber(POISSON_RATIO));
    model.param().set("dielectric_constant", formatNumber(DIELECTRIC_CONSTANT));
  }

  private static void requireParameter(Model model, String name) {
    try {
      model.param().get(name);
    } catch (Exception error) {
      throw new RuntimeException("Expected parameter is missing: " + name, error);
    }
  }

  private static void printExpectedParameterStatus(Model model, String phase) {
    for (String name : REQUIRED_PARAMETERS) {
      try {
        System.out.println(
            "UNIT_DEBUG_PARAMETER,"
            + phase + ","
            + name + ","
            + sanitizeMessage(model.param().get(name)));
      } catch (Exception error) {
        System.out.println(
            "UNIT_DEBUG_PARAMETER,"
            + phase + ","
            + name + ",missing:"
            + sanitizeMessage(error.getMessage()));
      }
    }
  }

  private static void rebuildGeometry(Model model) {
    for (String componentTag : model.component().tags()) {
      for (String geometryTag : model.component(componentTag).geom().tags()) {
        model.component(componentTag).geom(geometryTag).run();
      }
    }
  }

  private static void remesh(Model model) {
    for (String componentTag : model.component().tags()) {
      for (String meshTag : model.component(componentTag).mesh().tags()) {
        model.component(componentTag).mesh(meshTag).run();
      }
    }
  }

  private static void clearOldSolutions(Model model) {
    for (String solutionTag : model.sol().tags()) {
      try {
        model.sol(solutionTag).clearSolution();
      } catch (Exception error) {
        System.out.println(
            "UNIT_DEBUG_CLEAR_SOLUTION_WARNING,"
            + solutionTag + ","
            + sanitizeMessage(error.getMessage()));
      }
    }
  }

  private static void runStationaryStudy(Model model) {
    String[] studies = model.study().tags();
    if (studies.length == 0) {
      throw new RuntimeException("No study found in verified base model.");
    }
    model.study(studies[0]).run();
  }

  private static double evaluateMaximum(Model model, String tag, String expression, String unit) {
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
      throw new RuntimeException("No geometry found in verified base model.");
    }
    return geometryTags[0];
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
    } catch (Exception error) {
      System.out.println("UNIT_DEBUG_COMPLETED,failed");
      error.printStackTrace(System.out);
      throw new RuntimeException(error);
    }
  }
}
