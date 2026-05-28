# Step 2C: COMSOL Java API Single-Case Report

## Date/time

- Attempted at: `2026-05-28 02:17:20 (UTC+0800)`

## Paths

- COMSOL batch executable: `C:\COMSOL62\Multiphysics\bin\win64\comsolbatch.exe`
- COMSOL compiler executable: `C:\COMSOL62\Multiphysics\bin\win64\comsolcompile.exe`
- Java model source: `C:\Users\19031\Documents\SoftSensor-DigitalTwin\scripts\comsol_api\SoftSensorSingleCase.java`
- Batch executable exists: `Yes`
- Compiler executable exists: `Yes`
- Java model source exists: `Yes`

## Execution

- Operating system: `Windows 11`
- Command attempted: `C:\Users\19031\Documents\SoftSensor-DigitalTwin\scripts\comsol_api\run_step2c_single_case.bat`
- Return code: `0`
- Generated model exists: `Yes`
- Single-case result CSV exists: `Yes`
- CSV written from COMSOL-evaluated log values: `Yes`

## Stdout excerpt

```text
Step 2C COMSOL Java API single-case demo
COMSOL batch executable: "C:\COMSOL62\Multiphysics\bin\win64\comsolbatch.exe"
COMSOL compiler executable: "C:\COMSOL62\Multiphysics\bin\win64\comsolcompile.exe"
Java source: "C:\Users\19031\Documents\SoftSensor-DigitalTwin\scripts\comsol_api\SoftSensorSingleCase.java"

Compiling Java API model source.
Compiler return code: 0

Running one compiled Java API model through COMSOL batch.
Command: "C:\COMSOL62\Multiphysics\bin\win64\comsolbatch.exe" -inputfile "C:\Users\19031\Documents\SoftSensor-DigitalTwin\scripts\comsol_api\SoftSensorSingleCase.class" -outputfile "C:\Users\19031\Documents\SoftSensor-DigitalTwin\scripts\comsol_api\..\..\comsol\generated_single_case_model.mph"
*******************************************
***COMSOL 6.2.0.290 progress output file***
*******************************************
Thu May 28 02:17:06 GMT+08:00 2026
COMSOL Multiphysics 6.2 (开发版本: 290) 在批处理模式下启动
正在运行: C:\Users\19031\Documents\SoftSensor-DigitalTwin\scripts\comsol_api\SoftSensorSingleCase.class
---------- 当前进度: 100 % - 正在更新选择
Memory: 462/464 498/501
           当前进度:   0 % - 矩形 1
Memory: 466/466 503/503
           当前进度:   9 % - 形成联合体
Memory: 468/468 503/503
----       当前进度:  42 % - 解析域和空区域
---------- 当前进度: 100 % - 正在更新选择
顶点单元数：4
边界单元数：40
单元数：76
最小单元质量：0.6479
---------- 当前进度: 100 % - 提高单元质量
Memory: 747/762 854/871
Running one minimal stationary Solid Mechanics API demo case.
No design-space sweep is used in Step 2C.
<---- 研究 1/解 1 (sol1) 中的“编译方程: 稳态” ---------------------------------------------
开始于 2026年5月28日 上午2:17:17。
几何形函数: 二次巧凑边点单元
在 Intel64 Family 6 Model 186 Stepping 2, GenuineIntel 上运行。
在以下位置使用 1 个插槽： 小汁别乱跑 上（共 8 个内核）。
可用内存：16.08 GB。
           当前进度:   5 % - 编译方程: 稳态
Memory: 827/851 895/921
时间：1。
物理内存: 844 MB
虚拟内存: 907 MB
结束时间：2026年5月28日 上午2:17:18。
----- 研究 1/解 1 (sol1) 中的“编译方程: 稳态” -------------------------------------------->
<---- 研究 1/解 1 (sol1) 中的“因变量 1” ------------------------------------------------
开始于 2026年5月28日 上午2:17:18。
           当前进度:   5 % - 因变量 1
Memory: 845/851 907/921
求解时间：0 s。
物理内存: 845 MB
虚拟内存: 907 MB
结束时间：2026年5月28日 上午2:17:18。
----- 研究 1/解 1 (sol1) 中的“因变量 1” ----------------------------------------------->
<---- 研究 1/解 1 (sol1) 中的“稳态求解器 1” ----------------------------------------------
开始于 2026年5月28日 上午2:17:18。
线性求解器 
求解的自由度数：386（加上 1 个内部自由度）。
找到对称矩阵。
缩放因变量：
位移场 (comp1.u): 1
已使用正交零空间函数。
Iter      SolEst     Damping    Stepsize #Res #Jac #Sol   LinErr   LinRes
   1        0.52   1.0000000        0.52    1    1    1  4.7e-15  2.8e-15
---------- 当前进度: 100 % - 求解线性方程组
Memory: 860/861 917/921
求解时间：1 s。
物理内存: 860 MB
虚拟内存: 917 MB
结束时间：2026年5月28日 上午2:17:19。
----- 研究 1/解 1 (sol1) 中的“稳态求解器 1” --------------------------------------------->
Stationary study completed.
STEP2C_RESULT,53.0494112020,44.7776334005,22.6200991580
Stationary solve and required result evaluations completed.
The solved MPH file is saved by the COMSOL batch -outputfile option.
Fixed input parameters are documented in this Java source
... [excerpt truncated]
```

## Stderr excerpt

```text
Step 2C stderr log
```

## Conclusion

The COMSOL Java API single-case demo completed and created a model file plus a result CSV from the attempted stationary solve. This is an automation functionality demonstration, not a validated model.

## Recommended next step

Open and review the generated model in COMSOL Desktop to verify boundary assignments, plane strain formulation, mesh, and evaluated quantities before any small parameter batch is considered.

This step attempts one explicitly defined API demo case only. It does not read `data/design_space/design_parameters.csv`, run a sweep, train a model, or create final plots.
