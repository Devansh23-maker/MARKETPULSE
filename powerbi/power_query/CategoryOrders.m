let
  Raw = Csv.Document(File.Contents(ExportRoot & "\category_orders.csv"),[Delimiter=",", Encoding=65001, QuoteStyle=QuoteStyle.Csv]),
  Headers = Table.PromoteHeaders(Raw,[PromoteAllScalars=true]),
  Selected = Table.SelectColumns(Headers,{"order_id", "month", "state", "category", "gmv", "exposure", "delay"}),
  Clean = Table.ReplaceValue(Selected,"",null,Replacer.ReplaceValue,Table.ColumnNames(Selected)),
  Typed = Table.TransformColumnTypes(Clean,{{"order_id", type text}, {"month", type text}, {"state", type text}, {"category", type text}, {"gmv", Currency.Type}, {"exposure", Currency.Type}, {"delay", type number}},"en-US")
in Typed
