insert into {{ table_name }} 
select 'h10_main' as database_name,'user' as source_table_name,'pg' as database_type,'{}' as sql_query,'user' as target_table_name,
null as pattern,'["' || 'id in({{ add_conditions  }})' || '"]' as where_conditions,
' where id in({{ add_conditions  }}) ' as add_conditions 
UNION ALL
select 'h10_main' as database_name,'User2Account' as source_table_name,'pg' as database_type,'{}' as sql_query,'User2Account' as target_table_name,
null as pattern,'["' || 'user_id in({{ add_conditions  }})' || '"]' as where_conditions,
' where user_id in({{ add_conditions  }})' as add_conditions 
UNION ALL
select 'h10_main' as database_name,'Account' as source_table_name,'pg' as database_type,'{}' as sql_query,'Account' as target_table_name,
null as pattern,'["' || 'id in({{ add_conditions  }})' || '"]' as where_conditions,
' where id in({{ add_conditions  }})' as add_conditions 
union all
select 'h10_main' as database_name,'AccountMetadata' as source_table_name,'pg' as database_type,'{}' as sql_query,'AccountMetadata' as target_table_name,
null as pattern,'["' || 'Account_id in({{ add_conditions  }})' || '"]' as where_conditions,
' where "Account_id" in({{ add_conditions  }})' as add_conditions 
union all
select 'h10_main' as database_name,'UserMetadata' as source_table_name,'pg' as database_type,'{}' as sql_query,'UserMetadata' as target_table_name,
null as pattern,'["' || 'user_id in({{ add_conditions  }})' || '"]' as where_conditions,
' where user_id in({{ add_conditions  }})' as add_conditions 
union all
select 'h10_main' as database_name,'UsesBalanceOfAccount' as source_table_name,'pg' as database_type,'{}' as sql_query,'UsesBalanceOfAccount' as target_table_name,
null as pattern,'["' || 'Account_id in({{ add_conditions  }})' || '"]' as where_conditions,
' where "Account_id" in({{ add_conditions  }})' as add_conditions 
union all
select 'h10_main' as database_name,'StripeSubscription' as source_table_name,'pg' as database_type,'{}' as sql_query,'StripeSubscription' as target_table_name,
null as pattern,'["' || 'Account_id in({{ add_conditions  }})' || '"]' as where_conditions,
' where "Account_id" in({{ add_conditions  }})' as add_conditions 
union all
select 'h10_main' as database_name,'SpApiAuthTokenOfAccount' as source_table_name,'pg' as database_type,'{}' as sql_query,'SpApiAuthTokenOfAccount' as target_table_name,
null as pattern,'["' || 'Account_id in({{ add_conditions  }})' || '"]' as where_conditions,
' where "Account_id" in({{ add_conditions  }})' as add_conditions 