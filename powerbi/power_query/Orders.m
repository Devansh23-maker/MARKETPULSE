let
  Raw = Csv.Document(File.Contents(ExportRoot & "\orders.csv"),[Delimiter=",", Encoding=65001, QuoteStyle=QuoteStyle.Csv]),
  Headers = Table.PromoteHeaders(Raw,[PromoteAllScalars=true]),
  Selected = Table.SelectColumns(Headers,{"order_id", "buyer", "month", "state", "seller_id", "category", "status", "gmv", "delay", "exposure", "holidays", "score", "seller_state"}),
  Clean = Table.ReplaceValue(Selected,"",null,Replacer.ReplaceValue,Table.ColumnNames(Selected)),
  Typed = Table.TransformColumnTypes(Clean,{{"order_id", type text}, {"buyer", type text}, {"month", type text}, {"state", type text}, {"seller_id", type text}, {"category", type text}, {"status", type text}, {"gmv", Currency.Type}, {"delay", type number}, {"exposure", Currency.Type}, {"holidays", type number}, {"score", type number}, {"seller_state", type text}},"en-US")
in Typed
