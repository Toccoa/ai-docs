# 原文存档｜MockMaster: How to Automock Your Friends and Services

> 来源：arXiv:2611.38887v1（cs.SE）　｜　日期：2026-11-28
> 原文链接：https://arxiv.org/abs/2611.38887
> 说明：本文件为原文存档（arXiv HTML 清洗后的纯文本，止于 References 之前），供与中文译文对照。

---

Modern cloud applications are built from independent components that communicate over APIs. Testing these applications is challenging because their components may be difficult to deploy, be owned by other teams, or have test-disrupting side-effects. Developers therefore turn to mocks to simulate such components. Manually written mocks are, however, brittle, costly to maintain, prone to errors, and typically cover only a small fraction of possible behaviors; relying on them confronts developers with the testing version of the infamous regular-expression adage: “I had a testing problem, so I wrote a mock. Now I have two problems.”
We present MockMaster, a system that automatically generates mocks for cloud APIs and service-based applications from their API specifications. MockMaster combines LLM agents with symbolic techniques, eliminating the need for developers to implement mocks by hand. MockMaster can repeatedly execute a test while varying mock behavior, including failures and edge cases. Across
RESTful service benchmarks comprising
kloc, MockMaster achieves industry standard code coverage of excellent/acceptable for
of the
, discovers a total of
distinct 500 errors, and eliminates flaky tests, all while costing less than
$
\$0.20
per service.
1. Introduction
Modern cloud applications are built from multiple components that communicate over APIs. Directly testing such applications can be difficult or infeasible: components may be owned by other teams, difficult to deploy in a test environment, or have side-effects that make repeated testing impractical. To overcome these problems, developers commonly use mocks to simulate these components during testing. Manually written mocks are no panecea: they are brittle, error-prone, and costly to maintain (Spadini et al., 2017; Mostafa and Wang, 2014). Worse, developers must decide which behaviours a mock will exhibit and implement each of them. Minimising effort encourages mocks that typically cover only a small subset of behaviours, concentrating on common or happy-path responses.
We address this limitation by treating mock generation as a sampling problem. The space of possible responses from even a single API can be enormous, making exhaustive testing impractical. Independently sampling complete responses can repeatedly exercise similar behaviours while leaving other parts of the response space unexplored. MockMaster instead uses the API specification to decompose a response into its constituent components and an LLM to generate diverse, semantically meaningful values for each component. It then systematically recombines these values to construct mock responses. By explicitly seeking diversity at the component level, MockMaster uses each generated response to explore a different part of the API’s response space.
MockMaster uses these diverse responses to perform multi-trajectory testing. During a test, MockMaster intercepts calls to external APIs and supplies generated responses in place of the real service. By repeatedly executing the same test while varying these responses, MockMaster explores how the application behaves under different behaviours of its dependencies. These include common responses, unusual combinations of values, and failures such as timeouts and server errors, providing a form of chaos testing (Chang et al., 2015; Deligiannis et al., 2023). Multi-trajectory testing can therefore exercise application behaviours that a small, fixed set of manually authored mock responses would miss.
Behavioural diversity is important not only for increasing coverage, but also for detecting accidental assumptions about dependencies. Tests built around a small set of fixed mock responses can allow application code to depend on properties of those responses that the API does not guarantee (Spadini et al., 2017). MockMaster can instead generate spec-anticipatory responses: responses that differ from those produced by the current service implementation but remain consistent with its API specification. Testing against such responses can reveal assumptions that hold for the current implementation or mock, but need not hold for other implementations or future versions of the service, where such assumptions can lead to difficult-to-diagnose failures (Raemaekers et al., 2017).
We implement these ideas in MockMaster and evaluate the resulting system on ten RESTful service benchmarks. When compared with state-of-the-art test generation using developer-written mocks or live services, MockMaster improves line coverage by up to
percentage points on three benchmarks while achieving comparable coverage on the remaining seven, exposes more distinct failures on every benchmark, including an increase from 7 to 22 on one benchmark. Finally, generating mocks with MockMaster costs an average of less than
$
\$0.20
USD and takes about 2 to 54 minutes across all the benchmarks.
The key contributions of this work are:
•	• We introduce a novel system (MockMaster) that automatically generates high-quality mocks for cloud APIs and service-based applications using a combination of LLMs and symbolic techniques.

•	• We demonstrate how the use of large-language models, symbolic techniques, and the expressive specifications can be leveraged to, reliably, generate a diverse range of mock behaviors (Section 3).

•	• We present a specialized technique for generating mocks for database-backed applications by translating SQL queries into specifications and leveraging the power of our combined LLM and symbolic techniques (Section 4).

•	• We demonstrate how to create multi-trajectory tests (Section 5) that sample across the space of possible API behaviors for a single test input, to enhance test coverage, ensure failure modes are tested, uncover edge cases, and reduce the risk of introducing accidental assumptions about API behavioral guarantees.

•	• We evaluate on a comprehensive set of RESTful service evaluation benchmarks. On these benchmarks, MockMaster improves test coverage when compared to traditional hand-authored mocks by up to 8 to 12 percentage points on 3 benchmarks and meets human levels on the remaining cases, and based on the efficiency of the generated mocks, does so at under $

\$0.20

USD per service (Section 6).

•	• We leverage the fact that MockMaster generates a set of fully isolated and serialized tests to enable totally local runs. Our evaluations show (Section 6) that we can reduce test execution time (i.e. in CI runs) by up to 15
×

15\times

and entirely eliminate the issue of flakey tests.

2. MockMaster Workflow Overview
This section provides an overview of the design of the system, reviews prior work on automated test-input generation used by MockMaster, and then introduces our running example which we use to illustrate the how the system automatically generates mocks for external data-sources and services.
2.1. API Specification and Running Example
A critical issue in framing the problem of automated test generation is the choice which API specification language to use, as it directly impacts the expressiveness and precision of the generated tests as well as the practical utility of the resulting system. The most common specification language for RESTful APIs in use today is OpenAPI (OpenAPI, 2023). However, as systems have grown more complex and the quality bar has increased, there is increasing interest in more expressive and precise specification languages that can better capture the nuances of modern APIs – in industry Microsoft’s TypeSpec (TypeSpec, 2023) and Smithy (Smithy, 2023) from Amazon AWS and in technologies like Lean (Lean Source, 2024) or BAPI (Marron, 2026) coming out of academic research. In this work, we use TypeSpec as our API specification language and build our test generation framework and use a simple OpenAPI-To-TypeSpec converter11 1 Symbolic OpenAPI-to-TypeSpec converters https://typespec.io/docs/emitters/openapi3/cli/ can be used for direct translation. Alternatively emerging techniques for Agent driven specification extraction can be employed to create enriched TypeSpec specifications or to target more expressive systems (Marron, 2026; Lean Source, 2024). for compatibility with existing OpenAPI specifications.
For our running example we consider a conceptual e-commerce application from Morgan Stanley that responds to user requests for renting beach equipment based on expected weather conditions and predicted inventory availability. The core of the application logic (implemented in TypeScript) is shown in Figure 2 and the TypeSpec definitions for the weather forecast API and database queries are shown in Figure 1.
⬇
1 scalar Fahrenheit extends int32;
2 scalar Mph extends int32;
4 model TempRange { low: Fahrenheit; high: Fahrenheit; }
5 model WindSpeedRange { min: Mph; max: Mph; }
7 enum Detail {
8 HighWind,
9 Thunderstorm,
10 HighSurf, //perhaps added in an update
11 Sunny,
12 Cloudy,
14 }
16 model Forecast {
17 temp: TempRange;
18 windSpeed: WindSpeedRange;
19 stormWatch: boolean;
21 info: Detail[];
22 }
24 /** Get the weather forecast for tomorrow for a given city. **/
25 op getForecast(city: string): Forecast;
27 /** Get the temperature range for a given city. **/
28 op getTempRange(city: string): TempRange;
30 op getInventory(city: string): int32;
31 op completeReservation(city: string, quantity: int32): string;
Figure 1. Weather Forecast and Inventory Control specification (and API) in TypeSpec (TypeSpec, 2023).
The code in Figure 1 shows the TypeSpec definitions for the weather forecast API and inventory control API, including the models, enums, and API endpoints used in the rental service implementation.
The code in Figure 2 shows the implementation of the rental service, which makes use of the weather forecast and inventory control APIs. The first action in this code is to make a call to the getForecast API (perhaps implemented by wrapping the National Weather Service API (National Weather Service, 2024)) to retrieve the weather forecast for the specified location. The retrieved forecast is then checked for storm warnings and unsafe wind conditions before proceeding with inventory checks and reservation completion. As a safety measure there is also an assertion, just before completing the reservation, ensuring that only sunny or cloudy weather conditions are permitted for rental operations. As with many production systems, it is crucial to have such backstop safety checks in place to catch bugs that may be introduced during code development or evolution.
⬇
1 function handleRental(city: string, quantity: number): string
2 {
3 await forecast = getForecast(city);
4 if(forecast.stormWatch || checkUnsafeWinds(forecast.windSpeed)) {
5 return "Request cannot be fulfilled due to unsafe weather conditions.";
6 }
8 await inventory = getInventory(city);
9 if(inventory < quantity) {
10 return "Request cannot be fulfilled due to insufficient inventory.";
11 }
13 // Additional business logic ...
15 //Safety is our priority -- no predictions other than sun or clouds!
16 assert(forecast.info.every(v => v === Detail.Sunny || v === Detail.Cloudy));
18 return await completeReservation(city, quantity);
19 }
Figure 2. Rental service implementation which depends on calls to external service APIs (getForecast) and data sources (getInventory which retrieves inventory information from a MongoDB database).
In this example there is a bug where the initial forecast safety check is almost correct but, e.g. due to an oversight during a refactor, is not comprehensive enough to catch all unsafe weather conditions. In fact this code could run in production for an extended period of time before the specific set of conditions needed to trigger it are encountered. A quality test suite could expose this issue prior to deployment, but there are several aspects of this sample code that make writing comprehensive tests challenging – the reliance on external APIs and dynamic data sources, and the need to satisfy a specific set of (unusual) conditions that trigger the assertion.
The first challenge is the presence of the external weather forecast API, which introduces external variability and unpredictability in the test environment. The second challenge is use of an external data-source which introduces yet another external source of behavior. Finally, there is the actual bug that we want to expose, which occurs on specific combinations of weather conditions that may only appear under unusual circumstances – a day in which the weather service forecast indicates conditions that are storm-free and with low wind conditions but which would fail the safety assertion. Perhaps a situation with a day exhibiting high surf conditions from a distant storm but with no local warnings or high winds.
The previous state-of-the-art for testing this code involves either 1) running against live services and accepting the variable (flakey (Parry et al., 2022)) nature of the resulting test suite, 2) manually mocking the external services/data sources to create controlled test scenarios and paying the engineering costs associated with maintaining and updating these mocks (Spadini et al., 2017), or 3) “testing in production” and planning to have enough telemetry in place to detect and respond to issues quickly. All of these existing approaches are unattractive, and as we demonstrate there is actually an option
#

\#4
, which is to automatically generate a high-quality set of diverse mock values that comprehensively and deterministically test the and-to-end behavior the application.
2.2. Test-Input Generation
For the purposes of MockMaster, we can use any form of test-input generation technique to create initial test cases that will later be used to drive the automated mock generation process – this can range from existing human authored tests, to classic fuzzing techniques (fuzz, 2023), to genetic or reinforcement learning based input generators (Asif et al., 2026; Kim et al., 2024; Arcuri, 2019).
Table 1. Example input test cases for the handleRental API.
city
quantity
Long Beach
Huntington Beach
Huntington Beach
…
…
Newport Beach
In our running example, Figures 1 and 2, the input structure for handleRental is a simple location (as a string) and number, both of which can be easily generated in a comprehensive manner by the test-input generation techniques mentioned above. A partial set of possible set of inputs for the handleRental function is shown in Table 1. These input test cases illustrate a variety of possible scenarios for the handleRental function, including typical rentals and edge cases such as zero quantity.
Rental application
Test inputs:
t
…
t
n
…
t_{1},\ldots,t_{n},\ldots
Selected: (HB, 2)
city = HB, quantity = 2
getForecast(city)
getInventory(city)
MockMaster
Intercepted calls and mock-response caches
Forecast candidates for HB
{…, no-storm, ["Sunny"] }
{…, storm-warning, ["Thunderstorm"] }
Timeout
…
Inventory candidates for HB
…
0,\hskip 9.24994pt3,\hskip 9.24994pt10,\hskip 9.24994pt\ldots
getForecast(HB)
Selected: no-storm & Sunny
Weather checks pass
getInventory(HB)
Selected: 10
Further execution …
Test result
"Confirmed"
On cache misses Algorithm 1 is used
to generate candidate responses
Figure 3. Test execution with automatically generated mocks. The selected input uses Huntington Beach (HB) and quantity 2. MockMaster intercepts external API calls and returns candidate responses from per-API caches, generating candidates on cache misses. Orange arrows show API calls; green arrows show execution and selected mock responses.
2.3. Automated Mock Generation with LLM-Executed APIs
From this set of initial test inputs, a developer would normally need to write mock data manually for each of the external APIs that the application interacts with, ensuring that for each input test case and for any values it calls the API with, there is a data entry that corresponds to the expected response from the API. As this task is time consuming and error-prone, human developers often end up producing small mock datasets where the entries are happy path results22 2 Happy-path tests omit edge and failure cases – instead only covering common expected and successful interactions. and often designed so that a single entry can satisfy multiple test cases, reducing the overall effort required to maintain the mock dataset but with the secondary effect of reducing the effectiveness of the test scenarios.
The MockMaster algorithm operates by hooking into each API call in the application. As shown in Figures 3 and 2, whenever a test is run and a external API (or resource) is needed the call, and concrete argument values, are captured and MockMaster uses the algorithm in Algorithm 1 to generate a range of candidate mock responses which encompass a range of possible outcomes for the given arguments.
Table 2. Example cache of generated mock values for the getForecast API.
City
Forecast
Huntington Beach
{ {56, 72}, {0, 12}, false, ["Sunny"] }
Huntington Beach
{ {61, 78}, {5, 10}, true, ["Cloudy", "Thunderstorm"] }
…
…
Huntington Beach
{ {71, 85}, {5, 15}, false, ["Sunny", "HighSurf"] }
Huntington Beach
HTTP 500
…
…
Newport Beach
{ {64, 75}, {20, 40}, true, ["HighWind"] }
Newport Beach
{ {45, 64}, {5, 7}, false, [] }
Newport Beach
TIMEOUT
…
…
Figure 3 shows the overall architecture and flow the MockMaster system when run on a test-input. In this illustration the system is in the process of executing the test corresponding to with the input values city="Huntington Beach" (HB) and quantity=2. As the code executes and reaches the first API call, to getForecast, instead of executing the call to the actual API, MockMaster intercepts the call and generates a mock response based on the captured arguments and the candidate mock responses.
As shown in Table 2, the system maintains a cache of generated mock responses to improve efficiency and provide a variety of possible outcomes for an API call. In our example case this cache contains (or we can generate) several mock responses for the "Huntington Beach" city input – these include cases where the weather is sunny and storm free (a happy path), cases where there is a stormWatch, as well as the unusual case (which triggers our assert) of a warm sunny day but with dangerous surf. The MockMaster system can also generate failure (chaos (Chang et al., 2015; Deligiannis et al., 2023)) responses such as timeouts, network failures, or error responses such as HTTP 500.
The MockMaster system will first check if there are any cached mock responses for the given API call. If there are then it will simply select (via controlled random exploration) from the possible matches. If not then it uses the algorithm shown in Sections 3 and 4 to populate the cache with new values. It will then construct the return value and provide it to the calling code which will continue execution as if the API call had been made normally. This process is then repeated for each subsequent API call encountered during the test execution. As each API may have many possible responses we can re-run a given input multiple times, with different mock responses used each time, to do multi-trajectory testing and enhance coverage of possible API behaviors (Section 5). We repeat this process for each test input to systematically explore a comprehensive set of possible program executions.
In our running example the system might select the happy-path value { {56, 72}, {0, 12}, false, ["Sunny"] } for the result of the getForecast API call and, as a result, we would cover the code associated with a successful rental and confirmation of the booking. On a subsequent run, the system might select a different mock response, e.g. the anomalous { {71, 85}, {5, 15}, false, ["Sunny", "HighSurf"] } result, which would catch the assertion failure. And even later runs might select the 500 response – ensuring testing of the application’s handling of server errors.
3. API Response Generation Algorithm
This section details the core algorithm used by MockMaster to generate mocked responses for arbitrary RESTful API calls. As database operations are a common and special case API, Section 4, describes how MockMaster specializes its response generation for database interactions when we have additional knowledge about database schema and query semantics.
Our objective is, when given the arguments for a call to an API, to generate a plausible response using only the information available in the API specification and the input arguments. A natural first attempt for solving this problem might be use directly prompt an LLM to (one-shot) generate the response object (Ruan et al., 2024; Tang et al., 2023) or to use a coding agent to implement a code-stub mock implementation that can be executed to produce the response (Ning et al., 2026). These techniques are highly effective when the API argument/result values are small (low context) and the API behavior is relatively simple. However, similar to issues seen when directly prompting LLMs to generate complex test API inputs (Ning et al., 2026; Egashira et al., 2026), when the API outputs become larger and have more intricate response structures, these approaches become less effective and suffer from limited variety in the output generated.
To counteract this tendency we adopt a similar approach to output generation as is used by Tecton for ensuring diverse coverage during input generation. The algorithm shown in Algorithm 1 illustrates this approach. Instead of using a purely AI driven approach, this algorithm combines a symbolic decomposition of the response type into its constituent components (getComponents), and then uses AI-driven value generation for each component (generateValues), a (neuro)symbolic recombination of these component values into a complete candiate response object (genSuccessOpts), and finally to ensure coverage of failure scenarios (genFailureOpts) is used to generate a set of possible failure responses.
Algorithm 1 Generating a set of possible API, success and failure, response values with MockMaster.
function ResultGen(args: String[], t: Type)
⊳
\triangleright
Returns output option success/failure tuple
components
←
\leftarrow
getComponents(t, ’res’)
for all c
∈
\in
components do
c.values
←
\leftarrow
generateValues(args, c)
end for
rsuccess
←
\leftarrow
genSuccessOpts(args, components)
rfailure
←
\leftarrow
genFailureOpts(args)
return (rsuccess, rfailure)
end function
The getComponents in Algorithm 1 recursively traverses a type structure to identify all primitive components: properties, array entries, or scalar declarations of primitive types (numbers, strings, booleans, etc.). These primitives form the atomic output spaces for subsequent test generation. GetComponents tracks a path: a dot-separated string (e.g., "res.temp.low.value" from the running example) that records the location of each primitive from the root of the structure. Using this recursive decomposition and path tracking enables the getComponents function to build up a (named) list of all the primitive values, their types, and corresponding paths needed to construct a complete response object. In the case of the TempRange type, this results in components shown shown in Table 3 – which has 2 primitive components corresponding to the low and high values of the TempRange model, each of which is of type int32, and at this stage, no values have been generated for them yet.
Table 3. Computed components for the TempRange type – prior to generating representative values.
Path
Type
Values
v.low.value
int32
∅
\emptyset
v.high.value
int32
∅
\emptyset
The generateValues function in Algorithm 1 takes the computed components and produces representative values for each primitive component to fill out their values. MockMaster uses a simple prompting structure for LLM generation of these values, based on classic black-box (or combinatorial) test construction (Kuhn et al., 2015), that provides a general prompt, the specifications of all relevant types, the input arguments for the API call, and then the path/type of the specific primitive for which values are being generated. A sample of this prompt33 3 This prompt has been simplified for space and clarity. The complete prompting scheme is included in the reproduction materials. is shown, in Figure 4 for generating the values for the v.low.value component.
LLM Prompt Context for v.low.value when the argument is "Huntington Beach".
System:
You are an expert in generating test values for software components. We are generating a mock stub for an API. You are given the API, a set of type definitions, and a path to a specific primitive component in the output value, and an input that the API is invoked with.
Your job is to generate a JSON array containing ONLY values strictly matching the specified data type and format that could be possible values for the given component in the output. The values in the array should be diverse, covering all possible interesting value equivalence classes as well as boundary conditions.
Context:
API: api getTempRange(city: string): TempRange;
DocComment: "/** Get the temperature range for a given city. **/"
Types: scalar Fahrenheit extends int32; model TempRange { low: Fahrenheit; high: Fahrenheit; }
Path: res.temp.low;
Args: "Huntington Beach"
Figure 4. Sample LLM prompt for generating values for the v.low.value component.
A key aspect of this prompt is that it is focused on the task of generating value for a single component of the result not the entire output. As seen in the prior Tecton (Asif et al., 2026) work this approach results in much more effective coverage of interesting test values and allows for much lower LLM inference costs than directly generating entire outputs at a time. In addition the explicit information on what inputs this output corresponds, and the information on the intent and expected behavior of the API ensures that the generated values are meaningful and relevant to the actual use case.
Table 4. LLM generated values for v.low.value and v.high.value in TempRange.
Path
Type
Values
v.low.value
int32
{
}
\{21,32,60,82\}
v.high.value
int32
{
}
\{40,70,84,95,110\}
Table 4 shows generated values for the v.low.value and v.high.value components in the TempRange. Note that the generated values cover a range of plausible temperatures and are representative of both expected (and boundary condition) values that one would expect for weather in a southern California beach city like Huntington Beach.
The final step in the process of generating test values for the TempRange model is to combine these LLM-generated primitive values from each component to create the full composite values needed for the mock implementation. There are multiple possibilities for this operation, including random, combinatorial generation, LLM driven, etc., and we leave a comprehensive evaluation and comparison of these to future work. Instead we take a simple, and effective, baseline approach of constructing one composite value at a time until we have used every generated primitive value at least once. This ensures that all generated primitive values are covered in the final set mock value choices while, as per the evaluation (Section 6), producing a set of mock results that is both comprehensive in terms of covering the generated primitive values and manageable in size.
Table 5. Example mock result set for the TempRange model by value saturation using the values from Table 4
v.low.value
v.high.value
TempRange
{low: 21, high: 40}
{low: 32, high: 40}
{low: 60, high: 95}
{low: 82, high: 70}
{low: 60, high: 84}
{low: 82, high: 110}
A possible set of mock results is shown in Table 5. In this table we see that each value for low and high has been used at least once in the mock result set. Further, the combinations include a range of possible quite plausible (low of 60 high of 84) and extreme (low of 21 high of 40) combinations. It is also possible that some combinations may not be semantically meaningful, such as the low temperature (82) that is higher than the high temperature (70). We do not attempt to filter these out here but instead rely on the API data-validation logic to catch and handle such cases if they are encountered44 4 Developments in improved API specification languages is an open research area and developments like executable pre/post conditions on APIs (Marron, 2026) or dependent logical types (Lean Source, 2024) are a promising direction for addressing such issues..
4. Database API Specialization
Given the prevalence of database operations in modern applications and the extensive experience LLMs have with understanding DB schema, queries, and database operations, MockMaster provides a custom path for mock generation when working with them.
If a database is used as an external dependency, MockMaster attempts to locate a schema declaration for the database. In the case of SQL a DDL or for NoSQL flavors we look for POJO (Plain Old Java Objects are often used in Spring Applications) or JSON Schema specifications. Then, if MockMaster is able to locate the schema, it will leverage the schema and the exact query syntax to augment the standard value generation prompt as described in Section 3 to generate contextually accurate mock data.
Thus, if in the running example the inventory Mongo database is defined with a POJO schema, then that schema, and the actual query text from the application are passed to the LLM as part of the prompt:
⬇
1 public class Inventory {
2 public String city;
3 public int quantity;
4 public double rate;
5 }
7 eq("city", "Huntington Beach")
With this additional context the LLM is able to generate semantically accurate and contextually relevant mock data for the query results. In our running example the mock result for the query might produce the following document result options:
⬇
1 [
2 {
3 "city": "Huntington Beach",
4 "quantity": 10,
5 "rate": 29.99
6 },
7 {
8 "city": "Huntington Beach",
9 "quantity": 0,
10 "rate": 19.99
11 }
13 ]
Selecting from these various possible outcomes, as described in Section 5, allows MockMaster to explore a range of these possible outcomes – in this case the scenario where there is ample inventory for the queried city, as well as the scenario where the inventory is unavailable for the requested day.
5. Multi-Trajectory Coverage
A key feature of the algorithms in Sections 3 and 4 is that they produce multiple possible versions of API responses or Database query results. This capability allows us to extend MockMaster to perform multi-trajectory coverage for each test input. In this form the system explores multiple possible execution paths that can result from different result values – normal values vs. extremes or failures vs. successes.
5.1. Failure Response Generation
The first step is to augment the LLM generated results in Sections 3 and 4, associated with successful returns, with additional failure variations to cover scenarios such as timeouts, authorization errors, network failures, and other exceptional conditions. Testing failure scenarios is notoriously difficult in traditional testing approaches and chaos testing these scenarios has been shown to reveals large numbers of (serious) issues (Spadini et al., 2017; Chang et al., 2015; Musuvathi et al., 2008) around untested (or under-tested) error scenarios.
RESTful APIs, and their specifications, often use implicit representations for failure responses, including HTTP status codes or special sentinel codes that are placed directly in the response body. Thus, instead of trying to roll this generation into the main response generation process (Sections 3 and 4), where the additional request to generate failure values can distract the model, MockMaster generates failure responses as a separate step, ensuring that the exploration of error scenarios is thorough and does not interfere with the generation of normal responses.
Given the more limited scope of the error generation task, and the implicit nature of many failure representations, we lean more heavily on the capabilities of the LLM for generation, and directly ask the LLM to generate a list of possible error responses for the given API call. The LLM is expected to reason about the API specification, the types, and the input arguments to enumerate all possible error responses.
LLM Prompt Context for generating error responses when the argument is "Huntington Beach".
System:
You are an expert in generating test values for software components. We are generating a mock stub for an API. You are given the API, a set of type definitions, and an input that the API is invoked with.
Your job is to generate a JSON array containing ONLY possible ERROR responses for the call. The array should include relevant error scenarios, such as invalid inputs, failed authentication, network errors, or other plausible conditions that could lead to a failure response.
Context:
API: api getTempRange(city: string): TempRange;
DocComment: "/** Get the temperature range for a given city. **/"
Types: scalar Fahrenheit extends int32; model TempRange { low: Fahrenheit; high: Fahrenheit; }
Args: "Huntington Beach"
Figure 5. Sample LLM prompt for generating error responses for a call to getTempRange when the argument is "Huntington Beach".
MockMaster uses a simple prompting structure for LLM generation that includes a general system prompt requesting only error responses, the specifications of all relevant types, and the input arguments for the API call. A (simplified) sample of this prompt is shown, in Figure 5 for generating the error responses for the API call.
Table 6. LLM generated error responses for a call to getTempRange when the argument is "Huntington Beach".
Code
Value
"Invalid city name"
"Timeout"
"Authentication failed"
"Error"
Table 6 shows generated values for the error responses for a call to getTempRange when the argument is "Huntington Beach". As can be seen, the LLM was aware of possible error types, and how they should be communicated as HTTP status codes, and is also able to generate appropriate error messages for each scenario based on any DocComments provided for the API.
Same initial input
("Huntington Beach", 2)
getForecast(city)
Terminated
503 Network error
Failure
getInventory(city)
getInventory(city)
getInventory(city)
Selected:
no-storm & Sunny
Terminated
503 Database error
Success
"Confirmed"
Declined
"Insufficient inventory"
Failure
Selected: 10
Selected: 0
Figure 6. Multi-trajectory exploration tree for the example, illustrating the ability to test failure logic and multiple failure scenarios over multiple trajectories starting from the same initial state.
5.2. Multi-Trajectory Exploration
Using the LLM value and LLM error generation techniques, along with the caching mechanisms described in Figure 3, we can implement a multi-trajectory exploration framework for API responses.
Each element in the cache is associated with a specific API call and its corresponding arguments. The value in the cache entry is a tuple of lists (Success[], Error[]). When an API call is made, the MockMaster framework intercepts it and checks if a matching set of argument values are in the cache. If not then MockMaster generates a set of possible successful continuations using the LLM value generation techniques from Sections 3 and 4, and also, generates a set of possible failure continuations based on the technique described in Section 5.1. These are then stored in the cache for efficient reuse.
Once MockMaster has ensured that the cache contains the needed value (either already existed or was populated) it can simply retrieve the corresponding lists. Using these lists MockMaster makes two randomized exploration decisions based on a configurable (
p
failure
p_{\text{failure}}
) parameter and randomized selection within the lists. The first is a decision on whether to follow a successful path or to explore an error path. The second decision is the selection of a specific continuation from the chosen path’s list of possibilities.
For example if
p
failure
p_{\text{failure}}
is set to 0.1, then there is a 10% chance that MockMaster will choose to explore an error path, and a 90% chance it will follow a successful path. In our example if the random value generated is say,
, the MockMaster will opt to follow the success path. It will then look at the list of possible successful continuations.
Here it will use a randomized choice of the specific continuation to follow. In our example it may select a result with a Sunny day and no storms, say index
in Table 2, and will marshal the value into the appropriate format for the application to consume and then continue execution. The current implementation of MockMaster uses a simple fully randomized approach for this selection. In many applications this is sufficient, but more sophisticated least-recently-used (LRU) or using history or prior API responses to guide the selection can be employed to improve exploration.
To drive the actual exploration, MockMaster runs each test input 3 times with a fixed set of
p
failure
p_{\text{failure}}
values ranging over [0.10, 0.30, 0.50]. Based on our experimental results, this design provides effective coverage and exploration, while the purely randomized approach allows for zero-coordination parallel execution of tests across multiple instances or threads.
Figure 6 illustrates the multi-trajectory exploration tree for the running example, highlighting how MockMaster can explore tests, both successful and failure paths, across multiple trajectories. This figure shows multiple trajectories all starting with the same initial input, "Huntington Beach" and then branching out into different trajectories based on various mock continuations.
In the first case MockMaster explores the path where the call to getForecast immediately fails with a network error and the application terminates. The next trajectory explores the path where the call to getForecast succeeds but the attempt to read the inventory from the database fails, leading to a different failure trajectory. The next two trajectories explore scenarios where the mocked calls on the paths succeed but the result values differ, thus leading to different end states for the application, and allowing MockMaster to thoroughly explore the space of possible application states and behaviors.
6. Evaluation
This section presents the results of the empirical studies conducted to assess MockMaster. Our evaluation aims to address the following research questions:
RQ1::
How do the MockMaster results compare with application-provided mocks and live-service backed executions w.r.t. code coverage and error detection?
RQ2::
What is the cost, in both time and LLM inference spend, of using MockMaster for test generation?
RQ3::
What is the effect of key MockMaster features on detection of edge-case or intermittent failure bugs compared to application-provided mocks?
RQ4::
As MockMaster enables the replacement of live services with mocks, how does this impact the overall testing experience in terms of flakiness and test-suite execution time?
6.1. Methodology
Table 7. RESTful service benchmarks statistics — Source LOC, total number of API endpoints, and number of mocked dependencies (Database and REST) in each service.
REST Service
Code Lines
Endpoints
Mocked DB
Mocked REST
CWA
3.9k
Cat Watch
9.6k
Feature Service
1.6k
Genome Service
22.1k
PetClinic
10.5k
User Management
2.8k
Project Tracking
3.7k
Person Controller
0.6k
Market
7.9k
Rental Service
2.9k

Figure 7. Comparison of Tecton with application-provided mocks/live services (baseline) vs. MockMaster on line and branch coverage.
This evaluation uses the publicly available RESTful benchmarks introduced by Decrop et al. (Decrop et al., 2025), which includes benchmarks that have been used to evaluate numerous RESTful API testing tools (Kim et al., 2025b; Kim et al., 2024; Xu et al., 2025; Kim et al., 2025a; Arcuri, 2019). As our focus is generating mocks for RESTful API testing, we selected
Java Spring Boot applications from these benchmarks based on four criteria: The selected application must 1) use at least one external service or data source, 2) have publicly available source code, 3) be usable, including all its dependencies, without payment, and 4) utilize 2 or more REST verbs (GET, POST, PUT, and DELETE). Our data set includes the Rental Service based on the Morgan Stanley tech demo application from the running example (Figure 2). It also includes 4 benchmarks, Person Controller, Market Rest, User Management, and Project Tracking, which also meet our criteria and have been heavily used in prior work (Kim et al., 2025b; Kim et al., 2024; Asif et al., 2026). Table 7 presents the summary statistics of data set, its benchmarks, their LOC, and number of endpoints.
For all experiments, we provide MockMaster with only the TypeSpec API specifications — no pre-existing mocks, implementation sources, or external dependencies. Although TypeSpec provides richer API specifications compared to traditional formats like OpenAPI, for the purposes of this evaluation, we generated the TypeSpec versions directly from the existing OpenAPI specifications via a mechanical OpenAPI-to-TypeSpec conversion and inspected to ensure that no additional data or behavior was introduced.
MockMaster generates a test suite for each service, writing all the test files to disk. It then starts the service under test (SUT) in a clean state and executes it on the generated tests. As each input is run, MockMaster generates appropriate mock responses and validates the behavior of the SUT. At no point is any data or network traffic sent by the SUT to actual external services — MockMaster fully mocks all interactions.
All experiments were conducted on a workstation equipped with an AMD 16 core Ryzen™ 9 9950X processor, 128 GB of RAM, and coverage measurements are taken with the Jacoco framework (JaCoco, 2024). To avoid spurious coverage results, we configure Jacoco to exclude all test and test-support files. The default LLM model used for MockMaster test generation is deepseek-chat (DeepSeek-V3.1) in non-thinking mode.
All tables report the median coverage values or average number of distinct 500 errors found per test generation run over
runs. The maximum variance in coverage results across MockMaster runs is
3\%
in line/branch coverage and the same set of 500 errors was detected on every run.
RQ1: Code Coverage and Error Detection
The first research question (RQ1) investigates the effectiveness of MockMaster in terms of code coverage and error detection across different RESTful service benchmarks. For this evaluation, we use Tecton (Asif et al., 2026), with the application-provided mocks or live services running, as the baseline for comparison against MockMaster. Prior work with Tecton has demonstrated its effectiveness in generating tests for RESTful APIs, outperforming other SotA approaches including higher code coverage and rate of error detection in these benchmarks.
As shown in Figure 7, MockMaster consistently produces high quality test coverage, in both line and branch coverage, when compared to Tecton with application-provided mocks or live services. In
of the benchmarks, MockMaster improves the coverage over Tecton with the application-provided mocking or live testing configurations. In the remaining
benchmarks, MockMaster achieves comparable coverage to application-provided mocks or live services, demonstrating its robustness across different scenarios.
Although the improvement over SotA is important, an equally important objective is to meet industry-standard criteria for what would be considered “sufficient” or “high-quality” test suites. According to standard guidelines for code coverage, such as those recommended by Google (Arguelles et al., 2020), coverage above
60\%
are considered sufficient, coverage above
75\%
is regarded as high-quality, while over
90\%
is considered exceptional. Notably,
100\%
coverage is usually considered an anti-pattern, associated with low quality tests (e.g. unlikely to expose actual faults), excessive CI costs, and maintenance overhead. Under this general guideline, the results in Figure 7 show that MockMaster achieves coverage levels that meet or exceed these industry standards in nine of ten benchmarks, with
exceptional,
high-quality, and
sufficient coverage, demonstrating that MockMaster facilitates the generation of high-quality test suites.
Table 8. Distinct 500 Errors triggered with Tecton and application-provided mocks/live services vs. MockMaster generation.
REST Service
Tecton
MockMaster
CWA
Cat Watch
Feature Service
Genome Service
PetClinic
User Management
Project Tracking
Person Controller
Market
Rental Service
In addition to raw coverage improvements, MockMaster also increases the number of exposed application failures, as illustrated in Table 8. This figure reports the number of distinct 500 errors encountered during testing for Tecton, with application-provided mocks or live services, vs. MockMaster. Each failure was binned base on the exception line number and de-duplicated. Representative values for each bin were used to manually verify that the error was, in fact, a real bug and that it was a distinct root cause from other failures – thus each failure represent a distinct bug and fix that would be needed.
In all benchmarks, MockMaster exposes more distinct 500 errors than Tecton, finding 119 compared to 60. In the Genome benchmark, which has the largest number of external dependencies, the difference increases from
to
!
A critical observation is that, even in cases where MockMaster did not improve code coverage metrics, such the Market or Project Tracking benchmarks, it still exposed additional server failures. Thus, MockMaster’s benefits are not captured by coverage alone: its meaningful and diverse mock responses expose failures that prior work missed despite comparable coverage.
RQ2: Test & Mock Generation Costs
A key consideration in evaluating MockMaster is the cost associated with test and mock generation, both in terms of generation time and monetary expense. These costs are summarized in Table 9.
Across the ten benchmarks, mock generation took from
to
minutes with time depending heavily on the number and complexity of the API endpoints that required mock generation. The average cost per benchmark ranges from
$
\$0.01
to
$
\$0.17
Table 9. Average time (Minutes) for MockMaster mock generation and LLM inference cost (USD) per benchmark.
REST Service
Time (Min)
Cost (USD)
CWA
Cat Watch
Feature Service
Genome Service
PetClinic
User Management
Project Tracking
Person Controller
Market
Rental Service
MockMaster was designed to focus LLMs on the constrained task of individual value generation, not entire response generation as prior work does. This focus requires fewer tokens, reduces the time required to generate a mock response, even for the more complex benchmarks, and keeps the monetary cost low.
Critically, as MockMaster stores (and fetches) the generated mocks from a cache, it is possible to serialize the generated mocks and store them as part of the test-suite. This feature allows reuse of the mocks across multiple test runs, reducing the need for repeated mock generation, and further lowering the effective monetary and computational costs.
RQ3: MockMaster Ablation
To understand the individual contributions of the successful value generation path (Section 3) and the failure injection path (Section 5.1), we analyze the number of 500 errors exposed by each component separately.
The results shown in Table 10 show, for each REST service, the number of 500 errors exposed by the value generation alone (Value Generation column) and the additional errors exposed by the adding failure injection (Failure Injection column). As can be seen, both components contribute to the exposure of 500 errors. Interestingly, despite the conventional wisdom that failure injection is a major driver for exposing 500 errors in otherwise untested (or lightly tested) code, our results show that the ability to generate a diverse set of successful responses can be just as effective in uncovering previously unexplored program state and triggering errors.
Table 10. Features exposing each 500 error — Value Generation reporting the number of errors exposed when only generating successful responses (Section 3) vs. Failure Injection reporting the number of additional errors exposed when injecting failures (Section 5.1).
REST Service
Value Generation
Failure Injection
CWA
Cat Watch
Feature Service
Genome Service
PetClinic
User Management
Project Tracking
Person Controller
Market
Rental Service
In addition, we identified a (smaller) number of failure cases where the ability to do multi-trajectory exploration, and mixing a combination of failure and successful responses across multiple operations, was critical to uncovering a failure. A key question for future work is exploring more systematic approaches for exploring these interactions and potentially correlating state in mock generated responses (Musuvathi et al., 2008; Wu et al., 2022; Atlidakis et al., 2019).
RQ4: Test Suite Performance and Reliability
Although mocking is usually done to eliminate the need to deploy and manage testing environments, it can also have significant implications for CI pipeline performance and reliability. MockMaster transforms a test run from a dependency-heavy execution, and one where we may need to block on multiple HTTP or database operations, to one that is entirely self-contained and all “external operations” are transformed into local memory lookups. As a result a single test, which may have previously taken multiple seconds or even minutes to setup and then execute, can now run in milliseconds entirely locally.
Table 11 shows the timing and test stability (flakiness) of the benchmarked REST services when using their application-provided harness compared to using MockMaster. The average time (over 10 runs) in minutes taken to run the tests using the corresponding harness (application-provided or MockMaster). The Stable column indicates if the test suite was stable (no flakiness) during execution.
Table 11. Comparison of test execution time and stability of test suites. Time columns indicate the average time taken to run the tests in minutes with application-provided testing harness and MockMaster. The Stable column indicates if the test suite was stable (no flakiness) during execution.

Tecton
MockMaster
REST Service
Time (Min)
Stable
Time (Min)
Stable
CWA
✓
\checkmark
✓
\checkmark
Cat Watch
×
\times
✓
\checkmark
Feature Service
✓
\checkmark
✓
\checkmark
Genome Service
×
\times
✓
\checkmark
PetClinic
✓
\checkmark
✓
\checkmark
User Management
✓
\checkmark
✓
\checkmark
Project Tracking
✓
\checkmark
✓
\checkmark
Person Controller
✓
\checkmark
✓
\checkmark
Market
✓
\checkmark
✓
\checkmark
Rental Service
×
\times
✓
\checkmark
The results in Table 11 demonstrate that MockMaster significantly improves test stability and execution time for benchmarks with external dependencies. In particular, benchmarks that rely on external services, such as hosted Git repositories or remote APIs, benefit the most from MockMaster’s ability to replace these dependencies with local mocks and see (sequential) runtimes drop by up to
×
15\times
. Further, by replacing calls to live external services (and forcing interleavings) MockMaster is able to eliminate the flakey behavior seen in several cases (such as the Catwatch benchmark which makes calls to github.com during test execution).
6.2. Threats to Validity
We discuss four threats to the validity of our results. The first concerns the construct validity of our baseline; the remaining three concern the extent to which our findings generalize beyond the studied services, specification language, and evaluation setting.
Fidelity of the baseline application harnesses and mocks. Our comparisons in RQ1, RQ3, and RQ4 use the harness and/or mocks provided as part of the benchmark application as the baseline. Our results depend on the quality of these baseline mocks and the extent to which they effectively test the behavior of the application. Although we have selected benchmarks with existing mocks and specifications, which are used broadly in the research literature (Decrop et al., 2025), the quality and completeness of the provided harnesses, including mocks and test inputs, has a direct influence on our comparative results.
Benchmark selection and representativeness. Our subjects are ten Java Spring Boot services drawn from an established public REST benchmark, filtered by the criteria described above and further restricted to services with an existing OpenAPI specification. This selection introduces possible biases including the ecosystem homogeneity, application scale, requirement specification availability criteria, and total number of benchmarks. As with any benchmark study, our results are subject to the assumption that that these applications are representative of the broader population of Java Spring Boot services.
Dependence on TypeSpec. MockMaster consumes TypeSpec specifications (TypeSpec, 2023). For this evaluation, every specification was obtained by mechanical OpenAPI-to-TypeSpec conversion, and were inspected to ensure that the conversion did not introduce any additional constraints or behavioral information. This design isolates the contribution of MockMaster from the expressiveness of the specification language. However, this conversion may not accurately represent the use of TypeSpec in practice. Further, we do not attempt to evaluate how our results transfer to other specification languages (e.g. Smithy (Smithy, 2023)). Thus, our findings are specific to the OpenAPI-to-TypeSpec conversion and may not generalize to other specification languages or native TypeSpec usage.
Error validity and transfer of false-positive rates. We use distinct HTTP 500 responses as our failure oracle, binned by the throwing source location and manually confirmed to be genuine, distinct defects. This methodology has three limitations. First, manual classification by the authors is subjective and subject to human error. Additionally, MockMaster generates spec-anticipatory responses: values that satisfy the specification but that the current dependency implementation may never return, including value combinations that are individually valid but jointly implausible (Section 3). This may lead to failures that are flagged as defects by our oracle but that would never occur in practice with the current dependency implementation and would be treated as false positives. In our experimental results, while unrealistic values were generated, all 500 error bins contained at least one true positive witness – indicating a genuine defect. Further, we claim that spec-anticipatory responses, even if currently infeasible, represent true latent defects that could manifest in future versions of the dependency and should be treated as such.
7. Related Work
Given the importance of, and challenges around, mocking in software testing there is an extensive history of research in the area, some of which has been cited throughout the prior sections. In this section we focus on key results and high level trends.
Practical Mocking Challenges: Empirical studies of mocking practices in software development have highlight the range of challenges developers face when creating and maintaining mocks (Spadini et al., 2017; Mostafa and Wang, 2014). These range from selecting which behaviors to model, the implementation effort required to create accurate mocks, and the ongoing maintenance burden as the system evolves. The result is that developers report skipping certain behaviors in their mocks, at the cost of test-suite quality, and focusing instead only on the most common or straightforward cases.
Flakey Tests and Chaos Testing: A major challenge when testing is the non-deterministic behavior of external services which, if not controlled or properly mocked, can lead to flaky tests that undermine confidence in the test suite. An empirical study by (Parry et al., 2022) investigates the developer experience with flaky tests, highlighting the challenges they pose for maintaining reliable test suites and continuous integration pipelines.
A related issue the is difficulty of testing failure scenarios – such as network delays or odd interleavings of operations. These are often overlooked by developers when writing tests, leading to gaps in test coverage and potential reliability issues, and are difficult to reproduce and test effectively. Techniques such as those proposed in (Deligiannis et al., 2023; Musuvathi et al., 2008; Chang et al., 2015) aim to address these challenges by systematically introducing failures and operations reorderings in a controlled manner to explicitly test these scenarios.
Automated Mock Generation Given these challenges, automated mock generation is a long-standing topic of research. Given the history there have been numerous approaches for generating the mock data/responses. These range from symbolic solving (de Halleux and Tillmann, 2010), to learning from existing production data (Tiwari et al., 2024), and applying search based fuzzing (Seran et al., 2026; Zhu et al., 2023), and of course using LLMs for mock generation (Ning et al., 2026).
Interestingly, Ning et al. (Ning et al., 2026) show the direct use of LLMs for generating mock data is unsatisfactory as “…LLMs and coding agents synthesize mocks merely to satisfy tests…”, a similar issue of writing tests “merely to cover code boost metrics” is also observed (Zhao et al., 2026; Egashira et al., 2026) when using LLMs to generate input values as well. Seran et al. (Seran et al., 2026) note multi-level schema extraction as a key an important future work item. Both of which are key features that MockMaster directly addresses these challenges by incorporating multi-level schema extraction and focused LLM operations in the mock generation process.
Agentic Tool Synthesis/Simulation: The topic of tool simulation and synthesis is closely related to automated mock generation, as both involve creating a controlled set of responses for simulating external systems for testing and evaluation purposes. ToolEmu, ToolAlpaca (Ruan et al., 2024; Tang et al., 2023) are examples of such frameworks, and use an LLM to simulate responses to tool uses (API calls) based on the arguments that an agent passes during its operation.
8. Conclusion
Testing service-based applications requires exploring both their inputs and behaviours of their dependencies. This work introduced MockMaster, which automates mock generation by combining structural decomposition, focused LLM generation of component values, and systematic recombination. This design allows MockMaster to construct diverse mock responses, and in combination with failure-injection and multi-trajectory testing, allows systematic exploration of both normal and failure scenarios.
Across
RESTful service benchmarks, MockMaster improves coverage on three and achieves comparable coverage on the remaining seven, while exposing more distinct server errors on every benchmark than testing with developer-written mocks or live services. This demonstrates that response diversity can improve fault detection and that coverage is a weak indicator of testing quality. These results, and the possibilities for improved test-suite performance, also demonstrate that MockMaster, and the approach it takes, represent a significant step towards more robust and comprehensive testing of service-based applications.
AI Use
The production and analysis of all results in this paper were directly performed by the authors. The content of this paper is human-authored with AI assistance for figure generation, reviews for data transcription errors, formatting issues, and proofing suggestions to improve the manuscript.
Data-Availability Statement
All code, data, and benchmarks used in this study are in active development, are publicly available, and open source licensed at https://github.com/BosqueLanguage/BosqueCore and https://github.com/BosqueLanguage/BSQON.
An archival reproduction package is available to facilitate independent use of our results and is located at https://zenodo.org/records/24181222. This data includes a runnable version of the tool, the parameters used for the results in this paper, and archived output test suites.