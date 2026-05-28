import com.comsol.model.*;
import com.comsol.model.util.*;

import java.util.Locale;

/**
 * Minimal COMSOL Java API single-case demo for a soft dielectric layer.
 *
 * This model is an API functionality test, not a validated scientific model.
 * It solves one explicitly defined case only and does not read the design
 * space table.
 */
public class SoftSensorSingleCase {

  private static final String PROJECT_ROOT =
      "C:/Users/19031/Documents/SoftSensor-DigitalTwin";
  public static Model run() throws Exception {
    Model model = ModelUtil.create("Model");
    model.label("generated_single_case_model.mph");
    model.modelPath(PROJECT_ROOT);

    model.param().set("width", "5[mm]", "Dielectric layer width");
    model.param().set("E_kPa", "100[kPa]", "Young's modulus");
    model.param().set("thickness_um", "300[um]", "Initial dielectric thickness");
    model.param().set("pressure_kPa", "10[kPa]", "Applied top pressure");
    model.param().set("poisson_ratio", "0.45", "Poisson's ratio");
    model.param().set("dielectric_constant", "2.5", "Relative dielectric constant metadata");

    model.component().create("comp1", true);
    model.component("comp1").geom().create("geom1", 2);
    model.component("comp1").geom("geom1").lengthUnit("mm");
    model.component("comp1").geom("geom1").create("r1", "Rectangle");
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

    // For this COMSOL rectangle, boundary 2 is the bottom edge and boundary 4 is the top edge.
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

    System.out.println("Running one minimal stationary Solid Mechanics API demo case.");
    System.out.println("No design-space sweep is used in Step 2C.");
    model.study("std1").run();
    System.out.println("Stationary study completed.");

    double maxDisplacementUm = evaluateMaximum(
        model, "eval_disp", "sqrt(u^2+v^2)", "um");
    double compressionUm = evaluateMaximum(
        model, "eval_comp", "-v", "um");
    double maxStressKPa = evaluateMaximum(
        model, "eval_stress", "solid.mises", "kPa");

    System.out.printf(
        Locale.US,
        "STEP2C_RESULT,%.12g,%.12g,%.12g%n",
        maxDisplacementUm,
        compressionUm,
        maxStressKPa);
    System.out.println("Stationary solve and required result evaluations completed.");
    System.out.println("The solved MPH file is saved by the COMSOL batch -outputfile option.");
    System.out.println("Fixed input parameters are documented in this Java source and saved model.");
    System.out.println("Max strain is not exported in this first API demo; expression validation remains future work.");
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

  public static void main(String[] args) {
    try {
      ModelUtil.initStandalone(true);
      run();
      System.out.println("Step 2C API single-case demo completed successfully.");
    } catch (Exception error) {
      System.err.println("Step 2C API single-case demo failed.");
      error.printStackTrace();
      throw new RuntimeException(error);
    }
  }
}
