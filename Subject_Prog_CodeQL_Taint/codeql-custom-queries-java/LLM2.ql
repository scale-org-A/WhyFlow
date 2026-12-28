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
 import semmle.code.java.dataflow.ExternalFlow
 
 class UntrustedDataToExternalAPI extends TaintTracking::Configuration {
   
   UntrustedDataToExternalAPI() { this = "Untrusted data to external API configuration" }
 
   override predicate isSource(DataFlow::Node source) {
     // Identify sources as untrusted data, e.g., data from external inputs
     source.asExpr() instanceof RemoteFlowSource
   }
 
   override predicate isSink(DataFlow::Node sink) {
     // Identify sinks as calls to external APIs
     sink.asExpr() instanceof ExternalAPICall
   }
 }
 
 from UntrustedDataToExternalAPI config, DataFlow::PathNode source, DataFlow::PathNode sink
 where config.hasFlowPath(source, sink)
 select sink.getNode(), source, sink, "Data provided remotely is used in this external API without sanitization, which could be a security risk."
 