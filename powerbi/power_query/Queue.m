let
  Raw = Csv.Document(File.Contents(ExportRoot & "\bi_queue.csv"),[Delimiter=",", Encoding=65001, QuoteStyle=QuoteStyle.Csv]),
  Headers = Table.PromoteHeaders(Raw,[PromoteAllScalars=true]),
  Selected = Table.SelectColumns(Headers,{"seller_id", "volume_rank", "priority", "eligible", "late", "rate", "gap", "exposure", "lower", "upper", "action", "driver"}),
  Clean = Table.ReplaceValue(Selected,"",null,Replacer.ReplaceValue,Table.ColumnNames(Selected)),
  Typed = Table.TransformColumnTypes(Clean,{{"seller_id", type text}, {"volume_rank", Int64.Type}, {"priority", type number}, {"eligible", Int64.Type}, {"late", Int64.Type}, {"rate", type number}, {"gap", type number}, {"exposure", Currency.Type}, {"lower", type number}, {"upper", type number}, {"action", type text}, {"driver", type text}},"en-US")
in Typed
