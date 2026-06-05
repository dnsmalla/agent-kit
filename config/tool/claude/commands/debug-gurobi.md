# Debug Gurobi Command

Debug Gurobi optimization model issues.

## Description
Diagnose and fix common Gurobi model problems.

## Instructions
1. Analyze the Gurobi model code
2. Check for common issues:
   - **Infeasible**: Check constraints for conflicts
   - **Unbounded**: Add missing bounds or objective
   - **Numerical issues**: Check for large coefficient ranges
   - **Slow solving**: Review parameters and model size
   - **Memory errors**: Check model scale

3. Provide specific diagnostics:
   ```python
   # Check model status
   if model.status == GRB.INFEASIBLE:
       model.computeIIS()
       model.write("model.ilp")
       print("Infeasible constraints written to model.ilp")
   
   # Check numerical range
   model.printStats()
   ```

4. Suggest fixes based on status

## Common Issues & Fixes

### Infeasible Model
- Review constraint conflicts
- Check data validity
- Use `computeIIS()` to identify minimal infeasible subsystem

### Unbounded Model
- Add missing variable bounds
- Check objective function
- Add constraints to bound feasible region

### Slow Performance
- Tune parameters (MIPGap, TimeLimit, Threads)
- Reduce model size (aggregate, decompose)
- Add valid inequalities or cuts

### Numerical Issues
- Scale coefficients (avoid 1e-6 to 1e6 range)
- Use NumericFocus parameter
- Reformulate constraints

## Example Usage
```
/debug-gurobi
```

Then provide model code or error message.

## Related
- Subagent: `agents/gurobi_specialist.md`
- Skill: `skills/gurobi_params.md`

