/**
 * @name Untrusted data passed to external API
 * @description Data provided remotely is used in this external API without sanitization, which could be a security risk.
 * @id java/untrusted-data-to-external-api
 * @kind path-problem
 * @precision low
 * @problem.severity error
 * @security-severity 7.8
 * @tags security external/cwe/cwe-20
 */

 import java
 import semmle.code.java.dataflow.DataFlow
 import semmle.code.java.security.Security
 
 class UntrustedSource extends RemoteFlowSource {
   UntrustedSource() { this instanceof Parameter }
 }
 
 predicate isExternalApiCall(MethodAccess call) {
   call.getTarget().(Method).getDeclaringType().hasQualifiedName("com.external.api", "ExternalAPI")
 }
 
 from UntrustedSource source, MethodAccess call
 where isExternalApiCall(call) and
       DataFlow::localFlow(source, call.getArgument(0))
 select source, call, "Untrusted data is passed to an external API without sanitization."
 