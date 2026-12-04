from SRC.agents.agent import build_search_agent,build_reader_agent,writer_chain,critic_chain


def run_research_pipeline(topic:str)->dict:

    state ={}

    print('\n'+'-'*50)
    print('STEP 1: Search agent is Working...')
    print('-'*50)

    search_agent = build_search_agent()
    search_result = search_agent.invoke({
        'messages':[('user',f'Find the recent, reliable and detailed information about: {topic}')]
    })
    state['search_results'] = search_result['messages'][-1].content

    print('\n search result',state['search_results'])

    #STEP 2: Reader Agent
    print('\n'+'-'*50)
    print('STEP 2: Reader agent is Working...')
    print('-'*50)

    reader_agent = build_reader_agent()
    reader_result = reader_agent.invoke({
        'messages':[('user',
                     f'Based on the following search results about "{topic}",'
                     f'pick the most relevant URL and Scrape it for deeper content.\n\n'
                     f'Search Results: \n {state["search_results"]}'
                 )]
              })

    state['scraped_content'] = reader_result['messages'][-1].content
    print('\n scraped content',state['scraped_content'])

    #STEP 3: Writer chain
    print('\n'+'-'*50)
    print('STEP 3: Writer chain is Working...')
    print('-'*50)

    research_combined = (
        f'SEARCH RESULTS : \n {state["search_results"]}\n\n'
        f'DETAILED SCRAPED CONTENT : \n {state["scraped_content"]}'
    )

    state['report'] = writer_chain.invoke({
        'topic': topic,
        'research':research_combined
    })

    print('\n Final Report \n',state['report'])

    #STEP 4: Critic Chain
    print('\n'+'-'*50)
    print('STEP 4: Critic Chain is Working...')
    print('-'*50)

    state['feedback'] = critic_chain.invoke({
        'report' : state['report']
    })

    print(f'\n Critic Report \n {state["feedback"]}')

    return state