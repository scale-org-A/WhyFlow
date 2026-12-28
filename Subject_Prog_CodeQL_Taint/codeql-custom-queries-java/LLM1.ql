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
 import semmle.code.java.dataflow.FlowSources
 import semmle.code.java.dataflow.TaintTracking
 
 /**
  * Configures the taint-tracking data flow for this query.
  */
 class UntrustedDataToExternalApiConfig implements TaintTracking::ConfigSig {
   
   // Define sources: remote input that could be controlled by a user
   predicate isSource(DataFlow::Node source) {
     source instanceof RemoteFlowSource
   }
 
   // Define sinks: any method call that is considered an external API
   predicate isSink(DataFlow::Node sink) {
     sink.asExpr() instanceof MethodAccess and
     sink.asExpr().(MethodAccess).getMethod().getDeclaringType().hasQualifiedName("com.external.api")
   }
 }
 
 module UntrustedDataToExternalApi = TaintTracking::Global<UntrustedDataToExternalApiConfig>
 
 /**
  * Query to identify the flow of untrusted data from remote sources to external API calls without sanitization.
  */
 from DataFlow::Node source, DataFlow::Node sink
 where
   UntrustedDataToExternalApi::flow(source, sink)
 select source, "Untrusted data flows to an external API.", sink, sink.toString()
 