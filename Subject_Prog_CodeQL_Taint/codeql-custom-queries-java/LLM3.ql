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
 import semmle.code.java.dataflow.ExternalFlow
 import semmle.code.java.security.RemoteFlowSource
 
 class UntrustedSourceToExternalAPI extends TaintTracking::Configuration {
   UntrustedSourceToExternalAPI() { this = "Untrusted source to external API" }
 
   override predicate isSource(DataFlow::Node source) {
     source.asExpr() instanceof RemoteFlowSource
   }
 
   override predicate isSink(DataFlow::Node sink) {
     exists(MethodAccess ma |
       ma.getMethod().getDeclaringType().hasQualifiedName("java.net", _) and
       sink.asExpr() = ma.getArgument(0)
     )
   }
 }
 
 from UntrustedSourceToExternalAPI cfg, DataFlow::PathNode source, DataFlow::PathNode sink
 where cfg.hasFlowPath(source, sink)
 select sink.getNode(), source, sink, "Untrusted data is passed to an external API."
 