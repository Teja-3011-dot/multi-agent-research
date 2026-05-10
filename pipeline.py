from agents import build_reader_agent , build_search_agent , writer_chain , critic_chain

def run_research_pipeline(topic: str, question: str = None, pdf_path: str = None) -> dict:

    state = {} 
    actual_question = question if question else topic

    #search agent working
    print("\n"+"="*50)
    print("step 1 - search agent is working ....")
    print("\n"+"="*50)

    search_agent = build_search_agent()
    search_result = search_agent.invoke({
        "messages" : [("user", f"Find recent, reliable and detailed information about: {topic}")]
    })
    state["search_results"] = search_result['messages'][-1].content

    print("\n search result", state["search_results"])

    #reader agent working
    print("\n"+"="*50)
    print("step 2 - reader agent is scrapping top resources ....")
    print("\n"+"="*50)

    
    if pdf_path:
        reader_agent = build_reader_agent()
        reader_result = reader_agent.invoke({
            "messages": [("user",
                f"Extract all the text content from this PDF file: {pdf_path}"
            )]
        })
        state["pdf_content"] = reader_result['messages'][-1].content
    else:
        reader_agent = build_reader_agent()
        reader_result = reader_agent.invoke({
            "messages": [("user",
                f"Based on the following search results about '{topic}',"
                f"pick the most relevant URL and scrape it for deeper content.\n\n"
                f"Search Results:\n{state['search_results'][:800]}"
            )]
        })
        state["pdf_content"] = reader_result['messages'][-1].content

    print("\nscraped content\n", state['scraped_content'])

    #writer chain
    print("\n"+"="*50)
    print("step 3 - writer is drafting the report ....")
    print("\n"+"="*50)

    research_combined = (
        f"Search Results : \n {state['search_results']} \n\n"
        f"Detailed Scraped Content : \n {state['scraped_content']}"
    )

    state["report"] = writer_chain.invoke({
        "question":     actual_question,
        "pdf_content":  state["pdf_content"],
        "web_research": state["search_results"],
    })

    print("\n Final Report\n",state['report'])

    #critic report
    print("\n"+"="*50)
    print("step 4 - critic is reviewing the report ....")
    print("\n"+"="*50)

    state["feedback"] = critic_chain.invoke({
        "report" : state['report']
    })

    print("\n Critic Report \n",state['feedback'])

    return state

if __name__ == "__main__":
    topic = input("\n Enter a research topic :")
    run_research_pipeline(topic)
