// Create a Text parameter FolderPath pointing at results or example.
// Name this function Load. Enter each call in its own blank query.
(name as text) as table =>
let
    Path = Text.TrimEnd(FolderPath, {"\","/"}) & "\" & name & ".csv",
    Source = Csv.Document(File.Contents(Path),[Delimiter=",", Encoding=65001, QuoteStyle=QuoteStyle.Csv]),
    Headers = Table.PromoteHeaders(Source,[PromoteAllScalars=true]),
    Dates = {"snapshot","purchased","promised","delivered_day","purchase_day"},
    Whole = {"days_overdue","queue_rank","uncertain","capacity","orders","late_orders","slots","reviewed","poor_reviews","model_hits","promise_hits"},
    DecimalCols = {"gmv","delivered_gmv","late_rate","expected_rate","platform_rate","lower95","mix_gap","random_expected"},
    Types = List.Transform(Table.ColumnNames(Headers), each {_, if List.Contains(Dates,_) then type date else if List.Contains(Whole,_) then Int64.Type else if List.Contains(DecimalCols,_) then type number else type text}),
    Typed = Table.TransformColumnTypes(Headers, Types, "en-US")
in
    Typed
// Queries to create via Advanced Editor, each named after its CSV
// let Source = Load("Recovery") in Source
// let Source = Load("Delivery") in Source
// let Source = Load("Sellers") in Source
// let Source = Load("PolicyDay") in Source
// let Source = Load("Reviews") in Source
